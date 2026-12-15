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
