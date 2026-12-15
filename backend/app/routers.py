from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, Header, Response
from sqlalchemy.orm import Session

from . import clock, errors, schemas, services
from .database import get_db
from .models import Employee
from .money import to_major, to_minor

router = APIRouter(prefix="/api")

Db = Annotated[Session, Depends(get_db)]


def current_employee(
    db: Db, x_employee_id: Annotated[str | None, Header()] = None
) -> Employee:
    if x_employee_id is None:
        raise errors.Unauthenticated("Missing X-Employee-Id header.")
    try:
        emp_id = int(x_employee_id)
    except ValueError:
        raise errors.Unauthenticated("X-Employee-Id must be an integer.")
    emp = db.get(Employee, emp_id)
    if emp is None:
        raise errors.Unauthenticated("Unknown employee.")
    return emp


Actor = Annotated[Employee, Depends(current_employee)]


def to_claim_out(claim) -> schemas.ClaimOut:
    return schemas.ClaimOut(
        id=claim.id,
        employee_id=claim.employee_id,
        employee_name=claim.employee.name,
        category_id=claim.category_id,
        category_code=claim.category.code,
        category_name=claim.category.name,
        amount=to_major(claim.amount),
        expense_date=claim.expense_date,
        description=claim.description,
        status=claim.status,
        manager_comment=claim.manager_comment,
        created_at=claim.created_at,
        decided_at=claim.decided_at,
    )


@router.get("/employees", response_model=list[schemas.EmployeeOut], response_model_by_alias=True)
def employees(db: Db):
    return services.list_employees(db)


@router.get("/categories", response_model=list[schemas.CategoryOut], response_model_by_alias=True)
def categories(db: Db):
    return [
        schemas.CategoryOut(
            id=c.id,
            code=c.code,
            name=c.name,
            per_claim_limit=to_major(c.per_claim_limit),
            monthly_limit=to_major(c.monthly_limit),
        )
        for c in services.list_categories(db)
    ]


@router.get(
    "/employees/{employee_id}/spending",
    response_model=list[schemas.SpendingOut],
    response_model_by_alias=True,
)
def spending(
    employee_id: int,
    db: Db,
    today: Annotated[date, Depends(clock.today)],
    month: str | None = None,
):
    month_start = services.parse_month(month, today)
    return [
        schemas.SpendingOut(
            category_id=r["category_id"],
            code=r["code"],
            name=r["name"],
            used=to_major(r["used"]),
            monthly_limit=to_major(r["monthly_limit"]),
            remaining=to_major(r["remaining"]),
            per_claim_limit=to_major(r["per_claim_limit"]),
        )
        for r in services.spending_summary(db, employee_id, month_start)
    ]


@router.post("/claims", response_model=schemas.ClaimOut, status_code=201, response_model_by_alias=True)
def create_claim(
    body: schemas.ClaimCreate,
    db: Db,
    actor: Actor,
    today: Annotated[date, Depends(clock.today)],
):
    claim = services.create_claim(
        db,
        actor,
        body.category_id,
        to_minor(body.amount),
        body.expense_date,
        body.description,
        today,
    )
    return to_claim_out(claim)


@router.delete("/claims/{claim_id}", status_code=204)
def withdraw(claim_id: int, db: Db, actor: Actor):
    services.withdraw_claim(db, actor, claim_id)
    return Response(status_code=204)


@router.get("/claims", response_model=list[schemas.ClaimOut], response_model_by_alias=True)
def list_claims(
    db: Db,
    employeeId: int | None = None,
    managerId: int | None = None,
    status: str | None = None,
    categoryId: int | None = None,
):
    return [to_claim_out(c) for c in services.list_claims(db, employeeId, managerId, status, categoryId)]


@router.get("/claims/{claim_id}", response_model=schemas.ClaimOut, response_model_by_alias=True)
def get_claim(claim_id: int, db: Db):
    return to_claim_out(services.get_claim(db, claim_id))


@router.patch(
    "/claims/{claim_id}/approve", response_model=schemas.ClaimOut, response_model_by_alias=True
)
def approve(claim_id: int, db: Db, actor: Actor, body: schemas.DecisionIn | None = None):
    comment = body.comment if body else None
    return to_claim_out(services.approve_claim(db, actor, claim_id, comment))


@router.patch(
    "/claims/{claim_id}/reject", response_model=schemas.ClaimOut, response_model_by_alias=True
)
def reject(claim_id: int, db: Db, actor: Actor, body: schemas.DecisionIn | None = None):
    comment = body.comment if body else None
    return to_claim_out(services.reject_claim(db, actor, claim_id, comment))
