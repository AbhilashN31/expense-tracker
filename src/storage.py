"""In-memory storage for expenses.

Kept as a small, dependency-injectable class (rather than module-level globals)
so tests can spin up a fresh, isolated store per test instead of sharing state.
"""

from itertools import count
from src.schemas import Expense, ExpenseCreate


class ExpenseStore:
    def __init__(self) -> None:
        self._expenses: dict[int, Expense] = {}
        self._id_counter = count(start=1)

    def add(self, expense_in: ExpenseCreate) -> Expense:
        new_id = next(self._id_counter)
        expense = Expense(id=new_id, **expense_in.model_dump())
        self._expenses[new_id] = expense
        return expense

    def list_all(self) -> list[Expense]:
        return list(self._expenses.values())

    def filter_by_category(self, category: str) -> list[Expense]:
        return [
            e for e in self._expenses.values()
            if e.category.lower() == category.lower()
        ]

    def get(self, expense_id: int) -> Expense | None:
        return self._expenses.get(expense_id)

    def delete(self, expense_id: int) -> bool:
        if expense_id in self._expenses:
            del self._expenses[expense_id]
            return True
        return False

    def total(self) -> float:
        return round(sum(e.amount for e in self._expenses.values()), 2)

    def totals_by_category(self) -> dict[str, float]:
        totals: dict[str, float] = {}
        for e in self._expenses.values():
            totals[e.category] = round(totals.get(e.category, 0) + e.amount, 2)
        return totals

    def clear(self) -> None:
        """Reset the store to empty. Mainly used to isolate tests."""
        self._expenses.clear()
        self._id_counter = count(start=1)


# Single shared instance used by the running app (in-memory, resets on restart).
store = ExpenseStore()