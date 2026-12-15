from datetime import date

from sqlalchemy import select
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
    if amount_minor > category.per_claim_limit:
        raise errors.OverClaimLimit(
            f"Amount {fmt(amount_minor)} exceeds the {category.name} per-claim limit "
            f"of {fmt(category.per_claim_limit)}."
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


def approve_claim(db: Session, actor: Employee, claim_id: int, comment: str | None = None):
    return _decide(db, actor, claim_id, comment, Status.APPROVED)


def reject_claim(db: Session, actor: Employee, claim_id: int, comment: str | None = None):
    return _decide(db, actor, claim_id, comment, Status.REJECTED)
