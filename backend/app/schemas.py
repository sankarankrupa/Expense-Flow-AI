from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_validator
from pydantic.alias_generators import to_camel


class CamelModel(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel, populate_by_name=True, from_attributes=True
    )


class EmployeeOut(CamelModel):
    id: int
    name: str
    role: str
    manager_id: int | None


class CategoryOut(CamelModel):
    id: int
    code: str
    name: str
    per_claim_limit: float
    monthly_limit: float


class SpendingOut(CamelModel):
    category_id: int
    code: str
    name: str
    used: float
    monthly_limit: float
    remaining: float
    per_claim_limit: float


class ClaimCreate(CamelModel):
    category_id: int
    amount: Decimal = Field(gt=0, max_digits=9, decimal_places=2)
    expense_date: date
    description: str = Field(max_length=400)

    @field_validator("description")
    @classmethod
    def description_not_blank(cls, v: str) -> str:
        v = v.strip()
        if not v or len(v) > 200:
            raise ValueError("description must be 1 to 200 characters")
        return v


class DecisionIn(CamelModel):
    comment: str | None = Field(default=None, max_length=500)


class ClaimOut(CamelModel):
    id: int
    employee_id: int
    employee_name: str
    category_id: int
    category_code: str
    category_name: str
    amount: float
    expense_date: date
    description: str
    status: str
    manager_comment: str | None
    created_at: datetime
    decided_at: datetime | None
