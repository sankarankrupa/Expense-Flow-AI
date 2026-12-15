from datetime import date

import pytest
from conftest import MEALS, SUPPLIES, TODAY, TRAVEL

from app import clock, errors, services
from app.seed import seed

D = date(2026, 12, 10)


def emp(db, emp_id):
    return services.get_employee(db, emp_id)


def submit(db, who=2, category=MEALS, amount=125050, day=D, desc="Client lunch", today=TODAY):
    return services.create_claim(db, emp(db, who), category, amount, day, desc, today)


def test_clock_returns_a_date():
    assert isinstance(clock.today(), date)


def test_seed_is_idempotent(db):
    assert seed(db) is False
    assert [e.name for e in services.list_employees(db)] == [
        "Carol Manager",
        "Alice Employee",
        "Bob Employee",
    ]
    cats = services.list_categories(db)
    assert [c.code for c in cats] == ["TRAVEL", "MEALS", "ACCOMMODATION", "SUPPLIES"]
    assert cats[1].per_claim_limit == 200_000
    assert cats[1].monthly_limit == 1_000_000


def test_get_employee_not_found(db):
    with pytest.raises(errors.NotFound):
        services.get_employee(db, 999)


def test_create_claim_success(db):
    claim = submit(db)
    assert claim.status == "SUBMITTED"
    assert claim.amount == 125050


def test_create_claim_unknown_category(db):
    with pytest.raises(errors.NotFound):
        submit(db, category=99)


def test_create_claim_future_date(db):
    with pytest.raises(errors.FutureDate):
        submit(db, day=date(2026, 12, 16))


def test_create_claim_today_is_allowed(db):
    assert submit(db, day=TODAY).status == "SUBMITTED"


def test_per_claim_limit_boundary(db):
    assert submit(db, amount=200_000).amount == 200_000  # exactly 2000.00
    with pytest.raises(errors.OverClaimLimit) as exc:
        submit(db, amount=200_001)
    assert "2000.01" in exc.value.message
    assert "2000.00" in exc.value.message


def test_per_claim_limit_depends_on_category(db):
    assert submit(db, category=TRAVEL, amount=2_000_000).amount == 2_000_000
    with pytest.raises(errors.OverClaimLimit):
        submit(db, category=SUPPLIES, amount=500_001)


def test_get_claim_not_found(db):
    with pytest.raises(errors.NotFound):
        services.get_claim(db, 123)


def test_approve(db):
    claim = submit(db)
    out = services.approve_claim(db, emp(db, 1), claim.id, "  ok  ")
    assert out.status == "APPROVED"
    assert out.manager_comment == "ok"
    assert out.decided_at is not None


def test_approve_without_comment(db):
    claim = submit(db)
    assert services.approve_claim(db, emp(db, 1), claim.id).manager_comment is None


def test_reject_with_comment(db):
    claim = submit(db)
    out = services.reject_claim(db, emp(db, 1), claim.id, "No receipt")
    assert out.status == "REJECTED"
    assert out.manager_comment == "No receipt"


@pytest.mark.parametrize("comment", [None, "", "   "])
def test_reject_requires_comment(db, comment):
    claim = submit(db)
    with pytest.raises(errors.CommentRequired):
        services.reject_claim(db, emp(db, 1), claim.id, comment)
    assert services.get_claim(db, claim.id).status == "SUBMITTED"


def test_decide_by_non_manager_forbidden(db):
    claim = submit(db)
    with pytest.raises(errors.Forbidden):
        services.approve_claim(db, emp(db, 3), claim.id)
    with pytest.raises(errors.Forbidden):
        services.reject_claim(db, emp(db, 2), claim.id, "x")


def test_decide_non_submitted_conflict(db):
    claim = submit(db)
    services.approve_claim(db, emp(db, 1), claim.id)
    with pytest.raises(errors.InvalidState):
        services.approve_claim(db, emp(db, 1), claim.id)
    with pytest.raises(errors.InvalidState):
        services.reject_claim(db, emp(db, 1), claim.id, "late")


def test_decide_unknown_claim(db):
    with pytest.raises(errors.NotFound):
        services.approve_claim(db, emp(db, 1), 999)


def test_list_claims_filters(db):
    a = submit(db, who=2)
    b = submit(db, who=3, category=SUPPLIES, amount=100_000)
    services.approve_claim(db, emp(db, 1), a.id)
    assert [c.id for c in services.list_claims(db)] == [b.id, a.id]
    assert [c.id for c in services.list_claims(db, employee_id=2)] == [a.id]
    assert [c.id for c in services.list_claims(db, manager_id=1, status="SUBMITTED")] == [b.id]
    assert [c.id for c in services.list_claims(db, category_id=SUPPLIES)] == [b.id]
    assert services.list_claims(db, manager_id=2) == []


# ---------------------------------------------------------------- v2

LIMIT_CLAIM = 500_000  # SUPPLIES per-claim limit is 5000.00, monthly limit is 10000.00


def fill_supplies(db, who=2):
    """Two SUPPLIES claims of 5000.00 in December 2026 reach the monthly limit exactly."""
    a = submit(db, who=who, category=SUPPLIES, amount=LIMIT_CLAIM, day=date(2026, 12, 1))
    b = submit(db, who=who, category=SUPPLIES, amount=LIMIT_CLAIM, day=date(2026, 12, 2))
    return a, b


def test_month_bounds():
    assert services.month_bounds(date(2026, 12, 15)) == (date(2026, 12, 1), date(2027, 1, 1))
    assert services.month_bounds(date(2026, 2, 28)) == (date(2026, 2, 1), date(2026, 3, 1))


def test_parse_month():
    assert services.parse_month(None, TODAY) == date(2026, 12, 1)
    assert services.parse_month("2026-11", TODAY) == date(2026, 11, 1)
    for bad in ["2026-13", "2026-1", "abc", ""]:
        with pytest.raises(errors.ValidationFailed):
            services.parse_month(bad, TODAY)


def test_monthly_limit_reached_ac14_ac15(db):
    fill_supplies(db)  # exactly at the limit is accepted
    with pytest.raises(errors.MonthlyLimitExceeded) as exc:
        submit(db, category=SUPPLIES, amount=1, day=date(2026, 12, 3))
    assert "10000.00" in exc.value.message
    assert "remaining 0.00" in exc.value.message


def test_monthly_limit_partial_remaining(db):
    submit(db, category=SUPPLIES, amount=500_000, day=date(2026, 12, 1))
    submit(db, category=SUPPLIES, amount=300_000, day=date(2026, 12, 2))
    with pytest.raises(errors.MonthlyLimitExceeded) as exc:
        submit(db, category=SUPPLIES, amount=200_001, day=date(2026, 12, 3))
    assert "remaining 2000.00" in exc.value.message
    assert submit(db, category=SUPPLIES, amount=200_000, day=date(2026, 12, 3)).amount == 200_000


def test_rejected_and_withdrawn_do_not_count_ac16(db):
    a, b = fill_supplies(db)
    services.reject_claim(db, emp(db, 1), a.id, "No receipt")
    services.withdraw_claim(db, emp(db, 2), b.id)
    submit(db, category=SUPPLIES, amount=LIMIT_CLAIM, day=date(2026, 12, 3))
    submit(db, category=SUPPLIES, amount=LIMIT_CLAIM, day=date(2026, 12, 4))


def test_approved_counts_towards_limit(db):
    a, _ = fill_supplies(db)
    services.approve_claim(db, emp(db, 1), a.id)
    with pytest.raises(errors.MonthlyLimitExceeded):
        submit(db, category=SUPPLIES, amount=1, day=date(2026, 12, 3))


def test_other_month_and_other_employee_not_counted_ac17(db):
    fill_supplies(db, who=3)  # Bob, same month
    submit(db, category=SUPPLIES, amount=LIMIT_CLAIM, day=date(2026, 11, 20))
    submit(db, category=SUPPLIES, amount=LIMIT_CLAIM, day=date(2026, 11, 21))
    fill_supplies(db, who=2)  # Alice December is still empty


def test_monthly_limit_is_per_category(db):
    fill_supplies(db)
    assert submit(db, category=MEALS, amount=100_000, day=date(2026, 12, 3)).status == "SUBMITTED"


def test_receipt_window_ac18(db):
    with pytest.raises(errors.ExpenseTooOld):
        submit(db, day=date(2026, 11, 14))  # 31 days before 2026-12-15
    assert submit(db, day=date(2026, 11, 15)).status == "SUBMITTED"  # exactly 30 days


def test_duplicate_ac19(db):
    submit(db)
    with pytest.raises(errors.DuplicateClaim):
        submit(db)


def test_not_duplicate_ac20(db):
    first = submit(db)
    submit(db, amount=125051)  # different amount
    submit(db, day=date(2026, 12, 11))  # different date
    submit(db, category=TRAVEL)  # different category
    submit(db, who=3)  # different employee
    services.reject_claim(db, emp(db, 1), first.id, "No receipt")
    submit(db)  # original is REJECTED so it no longer counts


def test_duplicate_of_withdrawn_is_allowed(db):
    first = submit(db)
    services.withdraw_claim(db, emp(db, 2), first.id)
    submit(db)


def test_duplicate_of_approved_is_rejected(db):
    first = submit(db)
    services.approve_claim(db, emp(db, 1), first.id)
    with pytest.raises(errors.DuplicateClaim):
        submit(db)


def test_duplicate_is_checked_before_monthly_limit(db):
    fill_supplies(db)
    with pytest.raises(errors.DuplicateClaim):
        submit(db, category=SUPPLIES, amount=LIMIT_CLAIM, day=date(2026, 12, 2))


def test_spending_summary_ac21(db):
    submit(db, category=SUPPLIES, amount=300_000, day=date(2026, 12, 1))
    rejected = submit(db, category=SUPPLIES, amount=200_000, day=date(2026, 12, 2))
    services.reject_claim(db, emp(db, 1), rejected.id, "No receipt")
    rows = services.spending_summary(db, 2, date(2026, 12, 1))
    assert [r["code"] for r in rows] == ["TRAVEL", "MEALS", "ACCOMMODATION", "SUPPLIES"]
    supplies = rows[3]
    assert supplies["used"] == 300_000
    assert supplies["monthly_limit"] == 1_000_000
    assert supplies["remaining"] == 700_000
    assert supplies["per_claim_limit"] == 500_000
    assert rows[0]["used"] == 0
    assert all(r["used"] == 0 for r in services.spending_summary(db, 2, date(2026, 11, 1)))


def test_spending_summary_unknown_employee_ac22(db):
    with pytest.raises(errors.NotFound):
        services.spending_summary(db, 999, date(2026, 12, 1))


def test_withdraw_ac23(db):
    claim = submit(db)
    assert services.withdraw_claim(db, emp(db, 2), claim.id).status == "WITHDRAWN"


def test_withdraw_non_submitted_ac24(db):
    claim = submit(db)
    services.approve_claim(db, emp(db, 1), claim.id)
    with pytest.raises(errors.InvalidState):
        services.withdraw_claim(db, emp(db, 2), claim.id)


def test_withdraw_by_other_forbidden_ac25(db):
    claim = submit(db)
    for who in (1, 3):
        with pytest.raises(errors.Forbidden):
            services.withdraw_claim(db, emp(db, who), claim.id)


def test_withdraw_not_found(db):
    with pytest.raises(errors.NotFound):
        services.withdraw_claim(db, emp(db, 2), 999)


def test_decide_withdrawn_conflict_ac26(db):
    claim = submit(db)
    services.withdraw_claim(db, emp(db, 2), claim.id)
    with pytest.raises(errors.InvalidState):
        services.approve_claim(db, emp(db, 1), claim.id)
    with pytest.raises(errors.InvalidState):
        services.reject_claim(db, emp(db, 1), claim.id, "x")
