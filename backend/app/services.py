from datetime import date, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from . import errors
from .models import Category, Employee, ExpenseClaim, Role, Status, utcnow
from .money import fmt


def list_employees(db: Session) -> list[Employee]:
    return list(db.scalars(select(Employee).order_by(Employee.id)))


def list_categories(db: Session) -> list[Category]:
    return list(db.scalars(select(Category).order_by(Category.id)))


def get_employee(db: Session, employee_id: int) -> Employee:
    emp = db.get(Employee, employee_id)
    if emp is None:
        raise errors.NotFound(f"Employee {employee_id} not found.")
    return emp


COUNTED = (Status.SUBMITTED.value, Status.APPROVED.value)
RECEIPT_WINDOW_DAYS = 30


def month_bounds(day: date) -> tuple[date, date]:
    """First day of the month and first day of the next month."""
    start = day.replace(day=1)
    end = (start + timedelta(days=32)).replace(day=1)
    return start, end


def parse_month(month: str | None, today: date) -> date:
    """Parse YYYY-MM into the first day of that month. None means the month of today."""
    if month is None:
        return today.replace(day=1)
    try:
        return date.fromisoformat(f"{month}-01")
    except ValueError:
        raise errors.ValidationFailed("month must be in the form YYYY-MM.")


def _used(db: Session, employee_id: int, category_id: int, day: date) -> int:
    start, end = month_bounds(day)
    stmt = select(func.coalesce(func.sum(ExpenseClaim.amount), 0)).where(
        ExpenseClaim.employee_id == employee_id,
        ExpenseClaim.category_id == category_id,
        ExpenseClaim.status.in_(COUNTED),
        ExpenseClaim.expense_date >= start,
        ExpenseClaim.expense_date < end,
    )
    return int(db.scalar(stmt))


def _is_duplicate(
    db: Session, employee_id: int, category_id: int, expense_date: date, amount: int
) -> bool:
    stmt = (
        select(ExpenseClaim.id)
        .where(
            ExpenseClaim.employee_id == employee_id,
            ExpenseClaim.category_id == category_id,
            ExpenseClaim.expense_date == expense_date,
            ExpenseClaim.amount == amount,
            ExpenseClaim.status.in_(COUNTED),
        )
        .limit(1)
    )
    return db.scalars(stmt).first() is not None


def spending_summary(db: Session, employee_id: int, month_start: date) -> list[dict]:
    get_employee(db, employee_id)
    rows = []
    for cat in list_categories(db):
        used = _used(db, employee_id, cat.id, month_start)
        rows.append(
            {
                "category_id": cat.id,
                "code": cat.code,
                "name": cat.name,
                "used": used,
                "monthly_limit": cat.monthly_limit,
                "remaining": max(cat.monthly_limit - used, 0),
                "per_claim_limit": cat.per_claim_limit,
            }
        )
    return rows


def create_claim(
    db: Session,
    employee: Employee,
    category_id: int,
    amount_minor: int,
    expense_date: date,
    description: str,
    today: date,
) -> ExpenseClaim:
    category = db.get(Category, category_id)
    if category is None:
        raise errors.NotFound(f"Category {category_id} not found.")
    if expense_date > today:
        raise errors.FutureDate("Expense date must not be in the future.")
    if expense_date < today - timedelta(days=RECEIPT_WINDOW_DAYS):
        raise errors.ExpenseTooOld(
            f"Expense date is more than {RECEIPT_WINDOW_DAYS} days old."
        )
    if amount_minor > category.per_claim_limit:
        raise errors.OverClaimLimit(
            f"Amount {fmt(amount_minor)} exceeds the {category.name} per-claim limit "
            f"of {fmt(category.per_claim_limit)}."
        )
    if _is_duplicate(db, employee.id, category_id, expense_date, amount_minor):
        raise errors.DuplicateClaim(
            "A claim with the same category, date and amount already exists."
        )
    used = _used(db, employee.id, category_id, expense_date)
    if used + amount_minor > category.monthly_limit:
        raise errors.MonthlyLimitExceeded(
            f"{category.name} monthly limit of {fmt(category.monthly_limit)} would be exceeded. "
            f"Used {fmt(used)}, remaining {fmt(max(category.monthly_limit - used, 0))}."
        )
    claim = ExpenseClaim(
        employee_id=employee.id,
        category_id=category_id,
        amount=amount_minor,
        expense_date=expense_date,
        description=description,
        status=Status.SUBMITTED.value,
    )
    db.add(claim)
    db.commit()
    db.refresh(claim)
    return claim


def get_claim(db: Session, claim_id: int) -> ExpenseClaim:
    claim = db.get(ExpenseClaim, claim_id)
    if claim is None:
        raise errors.NotFound(f"Claim {claim_id} not found.")
    return claim


def list_claims(
    db: Session,
    employee_id: int | None = None,
    manager_id: int | None = None,
    status: str | None = None,
    category_id: int | None = None,
) -> list[ExpenseClaim]:
    stmt = select(ExpenseClaim).join(Employee, Employee.id == ExpenseClaim.employee_id)
    if employee_id is not None:
        stmt = stmt.where(ExpenseClaim.employee_id == employee_id)
    if manager_id is not None:
        stmt = stmt.where(Employee.manager_id == manager_id)
    if status is not None:
        stmt = stmt.where(ExpenseClaim.status == status)
    if category_id is not None:
        stmt = stmt.where(ExpenseClaim.category_id == category_id)
    return list(db.scalars(stmt.order_by(ExpenseClaim.id.desc())))


def _decide(
    db: Session, actor: Employee, claim_id: int, comment: str | None, new_status: Status
) -> ExpenseClaim:
    claim = get_claim(db, claim_id)
    claimant = get_employee(db, claim.employee_id)
    if actor.role != Role.MANAGER.value or claimant.manager_id != actor.id:
        raise errors.Forbidden("Only the claimant's manager can decide this claim.")
    if claim.status != Status.SUBMITTED.value:
        raise errors.InvalidState(f"Claim is {claim.status}, only SUBMITTED can be decided.")
    comment = comment.strip() if comment else None
    if new_status == Status.REJECTED and not comment:
        raise errors.CommentRequired("A comment is required to reject a claim.")
    claim.status = new_status.value
    claim.manager_comment = comment
    claim.decided_at = utcnow()
    db.commit()
    db.refresh(claim)
    return claim


def withdraw_claim(db: Session, actor: Employee, claim_id: int) -> ExpenseClaim:
    """FR-7 / BR-12: the claimant withdraws their own SUBMITTED claim."""
    claim = get_claim(db, claim_id)
    if claim.employee_id != actor.id:
        raise errors.Forbidden("Only the claimant can withdraw this claim.")
    if claim.status != Status.SUBMITTED.value:
        raise errors.InvalidState(f"Claim is {claim.status}, only SUBMITTED can be withdrawn.")
    claim.status = Status.WITHDRAWN.value
    db.commit()
    db.refresh(claim)
    return claim


def approve_claim(db: Session, actor: Employee, claim_id: int, comment: str | None = None):
    return _decide(db, actor, claim_id, comment, Status.APPROVED)


def reject_claim(db: Session, actor: Employee, claim_id: int, comment: str | None = None):
    return _decide(db, actor, claim_id, comment, Status.REJECTED)
