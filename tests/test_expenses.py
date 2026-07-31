"""Tests for the Smart Expense Tracker API.

Each test resets the shared in-memory store first (see `reset_store` fixture)
so tests don't leak state into one another.
"""

import pytest
from fastapi.testclient import TestClient

from src.main import app
from src.storage import store

client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_store():
    """Ensure every test starts with a clean, empty store."""
    store.clear()
    yield
    store.clear()


def make_expense(**overrides):
    payload = {
        "title": "Coffee",
        "amount": 4.5,
        "category": "Food",
        "date": "2026-07-01",
    }
    payload.update(overrides)
    return payload


def test_add_expense_returns_201_and_assigns_id():
    response = client.post("/expenses", json=make_expense())
    assert response.status_code == 201
    body = response.json()
    assert body["id"] == 1
    assert body["title"] == "Coffee"
    assert body["amount"] == 4.5
    assert body["category"] == "Food"
    assert body["date"] == "2026-07-01"


def test_add_expense_ids_increment():
    first = client.post("/expenses", json=make_expense(title="First")).json()
    second = client.post("/expenses", json=make_expense(title="Second")).json()
    assert first["id"] == 1
    assert second["id"] == 2


def test_add_expense_rejects_non_positive_amount():
    response = client.post("/expenses", json=make_expense(amount=0))
    assert response.status_code == 422

    response = client.post("/expenses", json=make_expense(amount=-5))
    assert response.status_code == 422


def test_add_expense_rejects_missing_fields():
    response = client.post("/expenses", json={"title": "Incomplete"})
    assert response.status_code == 422


def test_add_expense_rejects_invalid_date():
    response = client.post("/expenses", json=make_expense(date="not-a-date"))
    assert response.status_code == 422


def test_list_expenses_empty_initially():
    response = client.get("/expenses")
    assert response.status_code == 200
    assert response.json() == []


def test_list_expenses_returns_all():
    client.post("/expenses", json=make_expense(title="A", category="Food"))
    client.post("/expenses", json=make_expense(title="B", category="Transport"))

    response = client.get("/expenses")
    assert response.status_code == 200
    titles = {e["title"] for e in response.json()}
    assert titles == {"A", "B"}


def test_filter_by_category():
    client.post("/expenses", json=make_expense(title="Lunch", category="Food"))
    client.post("/expenses", json=make_expense(title="Bus", category="Transport"))
    client.post("/expenses", json=make_expense(title="Dinner", category="Food"))

    response = client.get("/expenses", params={"category": "Food"})
    assert response.status_code == 200
    titles = {e["title"] for e in response.json()}
    assert titles == {"Lunch", "Dinner"}


def test_filter_by_category_is_case_insensitive():
    client.post("/expenses", json=make_expense(title="Lunch", category="Food"))

    response = client.get("/expenses", params={"category": "food"})
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_filter_by_unknown_category_returns_empty_list():
    client.post("/expenses", json=make_expense(category="Food"))

    response = client.get("/expenses", params={"category": "Nonexistent"})
    assert response.status_code == 200
    assert response.json() == []


def test_get_single_expense():
    created = client.post("/expenses", json=make_expense()).json()
    response = client.get(f"/expenses/{created['id']}")
    assert response.status_code == 200
    assert response.json()["id"] == created["id"]


def test_get_single_expense_404_when_missing():
    response = client.get("/expenses/9999")
    assert response.status_code == 404


def test_total_with_no_expenses():
    response = client.get("/expenses/summary/total")
    assert response.status_code == 200
    assert response.json()["total"] == 0


def test_total_sums_all_expenses():
    client.post("/expenses", json=make_expense(amount=10, category="Food"))
    client.post("/expenses", json=make_expense(amount=5, category="Food"))
    client.post("/expenses", json=make_expense(amount=20, category="Transport"))

    response = client.get("/expenses/summary/total")
    assert response.status_code == 200
    assert response.json()["total"] == 35


def test_totals_by_category():
    client.post("/expenses", json=make_expense(amount=10, category="Food"))
    client.post("/expenses", json=make_expense(amount=5, category="Food"))
    client.post("/expenses", json=make_expense(amount=20, category="Transport"))

    response = client.get("/expenses/summary/by-category")
    assert response.status_code == 200
    assert response.json()["totals_by_category"] == {"Food": 15, "Transport": 20}


def test_totals_by_category_empty_when_no_expenses():
    response = client.get("/expenses/summary/by-category")
    assert response.status_code == 200
    assert response.json()["totals_by_category"] == {}


def test_delete_expense():
    created = client.post("/expenses", json=make_expense()).json()

    response = client.delete(f"/expenses/{created['id']}")
    assert response.status_code == 204

    response = client.get(f"/expenses/{created['id']}")
    assert response.status_code == 404


def test_delete_missing_expense_returns_404():
    response = client.delete("/expenses/12345")
    assert response.status_code == 404


def test_delete_then_totals_reflect_removal():
    created = client.post("/expenses", json=make_expense(amount=10, category="Food")).json()
    client.post("/expenses", json=make_expense(amount=5, category="Food"))

    client.delete(f"/expenses/{created['id']}")

    response = client.get("/expenses/summary/total")
    assert response.json()["total"] == 5