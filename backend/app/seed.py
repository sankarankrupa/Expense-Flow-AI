from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import Category, Employee, Role

# (code, name, per-claim limit, monthly limit) in paise
CATEGORIES = [
    ("TRAVEL", "Travel", 2_000_000, 5_000_000),
    ("MEALS", "Meals", 200_000, 1_000_000),
    ("ACCOMMODATION", "Accommodation", 1_500_000, 4_000_000),
    ("SUPPLIES", "Office Supplies", 500_000, 1_000_000),
]

EMPLOYEES = [
    (1, "Carol Manager", Role.MANAGER.value, None),
    (2, "Alice Employee", Role.EMPLOYEE.value, 1),
    (3, "Bob Employee", Role.EMPLOYEE.value, 1),
]


def seed(db: Session) -> bool:
    """Insert seed data when the database is empty. Returns True if seeded."""
    if db.scalars(select(Employee).limit(1)).first() is not None:
        return False
    for code, name, per_claim, monthly in CATEGORIES:
        db.add(Category(code=code, name=name, per_claim_limit=per_claim, monthly_limit=monthly))
    for emp_id, name, role, manager_id in EMPLOYEES:
        db.add(Employee(id=emp_id, name=name, role=role, manager_id=manager_id))
    db.commit()
    return True
