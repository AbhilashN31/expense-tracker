"""Pydantic models (request/response schemas) for the Expense Tracker API."""

from datetime import date as date_type
from pydantic import BaseModel, Field, ConfigDict


class ExpenseCreate(BaseModel):
    """Fields required to create a new expense. `id` is assigned by the server."""

    title: str = Field(..., min_length=1, description="Short description of the expense")
    amount: float = Field(..., gt=0, description="Expense amount, must be positive")
    category: str = Field(..., min_length=1, description="Category, e.g. 'food', 'travel'")
    date: date_type = Field(..., description="Date the expense occurred (YYYY-MM-DD)")


class Expense(ExpenseCreate):
    """Full expense record as stored and returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    id: int


class TotalResponse(BaseModel):
    """Response for the overall total endpoint."""

    total: float


class CategoryTotalsResponse(BaseModel):
    """Response for totals grouped by category."""

    totals_by_category: dict[str, float]