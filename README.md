1.What i have built?
# Smart Expense Tracker API
A lightweight REST API built with FastAPI for managing personal expenses.
-->Features:
-Add an expense (id, title, amount, category, date)
-View all expenses
-Filter expenses by category
-Calculate total expenses (overall and by category)
-Delete an expense

2.How to Install & Setup?
1. Clone or download this repository.
2. Install dependencies:
   In the Terminal(vs studio)/any terminal(cmd)
   pip install fastapi uvicorn pydantic pytest httpx.

3.How to Run the Server?
Start the local development server using Uvicorn:
(run this command in terminal) uvicorn src.main:app --reload.
The API will be available at http://127.0.0.1:8000.We can access the interactive Swagger documentation at http://127.0.0.1:8000/docs.

4.How to Run Tests?
Run the automated test suite using pytest:
pytest.

--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
SRC -- SOURCE CODE:
1.__init__.py
Packages Without __init__.py Work Automatically: Directories like src/ and tests/ can now be treated as packages or test suites without needing an __init__.py file inside them. Python will automatically recognize them as long as they contain valid .py modules (like main.py, schemas.py, or test_expenses.py).

How Imports Still Work: When you run commands like uvicorn src.main:app or execute pytest, Python looks at your project root and can resolve modules inside src/ directly as an importable package path.

When __init__.py Is Needed: You only strictly need an __init__.py if you want to execute package-level initialization code, define package-level variables, or control what gets imported when someone uses from src import *. For a clean, lightweight REST API assignment, omitting them completely breaks nothing and keeps the codebase minimal.

--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
2.schemas.py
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

--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
2.storage.py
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

#Single shared instance used by the running app (in-memory, resets on restart).
store = ExpenseStore()

--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
3.main.py
from fastapi import FastAPI, HTTPException, status
from fastapi.responses import HTMLResponse

from src.schemas import Expense, ExpenseCreate, TotalResponse, CategoryTotalsResponse
from src.storage import store

app = FastAPI(
    title="Smart Expense Tracker API",
    description="A simple REST API to manage personal expenses.",
    version="1.0.0",
)
@app.get("/", tags=["health"], response_class=HTMLResponse)
def root() -> str:
    """Basic health check / landing endpoint styled with advanced professional telemetry."""
    return """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Smart Expense Tracker API</title>
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600&family=Fira+Code:wght@400;500&display=swap');
            :root {
                --bg-dark: #050810;
                --card-bg: rgba(16, 32, 54, 0.45);
                --border-glow: rgba(100, 255, 255, 0.4);
                --text-main: #e0f7fa;
                --text-dim: #80deea;
                --accent-cyan: #00bcd4;
                --accent-glow: rgba(0, 188, 212, 0.5);
                --success-green: #00e676;
            }

            * {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }
            body {
                font-family: 'Inter', sans-serif;
                background-color: var(--bg-dark);
                color: var(--text-main);
                display: flex;
                justify-content: center;
                align-items: center;
                min-height: 100vh;
                overflow: hidden;
                position: relative;
            }
            body::after {
                content: " ";
                display: block;
                position: absolute;
                top: 0; left: 0; bottom: 0; right: 0;
                background: linear-gradient(rgba(18, 16, 16, 0) 50%, rgba(0, 0, 0, 0.25) 50%);
                background-size: 100% 4px;
                z-index: 2;
                pointer-events: none;
                opacity: 0.3;
            }
            .bg-lines {
                position: absolute;
                top: 0;
                left: 0;
                width: 100%;
                height: 100%;
                z-index: 0;
                opacity: 0.9;
                filter: drop-shadow(0 0 8px rgba(0, 188, 212, 0.7));
                animation: pulse-opacity 3s infinite alternate ease-in-out;
            }
            @keyframes pulse-opacity {
                0% { opacity: 0.5; filter: drop-shadow(0 0 4px rgba(0, 188, 212, 0.4)); }
                100% { opacity: 1.0; filter: drop-shadow(0 0 12px rgba(0, 188, 212, 0.9)); }
            }
            .main-card {
                position: relative;
                z-index: 3;
                background: var(--card-bg);
                backdrop-filter: blur(15px);
                -webkit-backdrop-filter: blur(15px);
                border: 1px solid var(--border-glow);
                border-radius: 16px;
                padding: 48px;
                width: 620px;
                text-align: center;
                animation: border-pulse 3s infinite alternate ease-in-out;
                box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
                display: flex;
                flex-direction: column;
                align-items: center;
                background-image: linear-gradient(to bottom right, rgba(255, 255, 255, 0.05), transparent);
            }

            @keyframes border-pulse {
                0% {
                    border-color: rgba(100, 255, 255, 0.2);
                    box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37), 0 0 10px rgba(0, 188, 212, 0.2);
                }
                100% {
                    border-color: rgba(0, 230, 255, 0.9);
                    box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37), 0 0 35px rgba(0, 230, 255, 0.8), inset 0 0 15px rgba(0, 188, 212, 0.4);
                }
            }
            .title-container {
                display: flex;
                align-items: center;
                gap: 12px;
                margin-bottom: 16px;
            }
            .emoji-icon {
                font-size: 24px;
            }
            h1 {
                font-size: 26px;
                font-weight: 600;
                color: var(--text-main);
                letter-spacing: -0.5px;
            }
            p.description {
                font-size: 15px;
                font-weight: 300;
                color: var(--text-dim);
                line-height: 1.6;
                margin-bottom: 24px;
                max-width: 90%;
            }
            .status-badge {
                display: inline-flex;
                align-items: center;
                gap: 8px;
                background: rgba(0, 0, 0, 0.3);
                border: 1px solid rgba(0, 230, 118, 0.3);
                color: var(--success-green);
                padding: 6px 14px;
                border-radius: 999px;
                font-family: 'Fira Code', monospace;
                font-size: 12px;
                font-weight: 500;
                margin-bottom: 24px;
                text-transform: uppercase;
                letter-spacing: 0.5px;
            }
            .status-dot {
                height: 8px;
                width: 8px;
                background-color: var(--success-green);
                border-radius: 50%;
                box-shadow: 0 0 8px var(--success-green);
                animation: blink 1.5s infinite;
            }
            @keyframes blink {
                0%, 100% { opacity: 1; }
                50% { opacity: 0.2; }
            }
            .telemetry-ticker {
                font-family: 'Fira Code', monospace;
                font-size: 11px;
                color: var(--accent-cyan);
                margin-bottom: 24px;
                background: rgba(0, 188, 212, 0.05);
                border: 1px dashed rgba(0, 188, 212, 0.2);
                padding: 4px 12px;
                border-radius: 4px;
            }

            .docs-button {
                background: transparent;
                border: 2px solid var(--accent-cyan);
                color: var(--accent-cyan);
                padding: 12px 24px;
                font-family: 'Inter', sans-serif;
                font-size: 14px;
                font-weight: 500;
                border-radius: 8px;
                cursor: pointer;
                transition: all 0.3s ease;
                text-decoration: none;
                display: inline-flex;
                align-items: center;
                gap: 8px;
                margin-bottom: 32px;
            }
            .docs-button:hover {
                background-color: var(--accent-cyan);
                color: var(--bg-dark);
                box-shadow: 0 0 20px var(--accent-glow);
                transform: translateY(-2px);
            }
            .footer-meta {
                font-family: 'Fira Code', monospace;
                font-size: 11px;
                color: rgba(128, 222, 234, 0.5);
                border-top: 1px solid rgba(100, 255, 255, 0.1);
                padding-top: 16px;
                width: 100%;
                letter-spacing: 0.5px;
            }
        </style>
    </head>
    <body>
        <svg class="bg-lines" viewBox="0 0 100 100" preserveAspectRatio="none">
            <defs>
                <linearGradient id="lineGradient" x1="0%" y1="0%" x2="100%" y2="0%">
                    <stop offset="0%" style="stop-color:#00bcd4;stop-opacity:0.6" />
                    <stop offset="100%" style="stop-color:#7c4dff;stop-opacity:0.9" />
                </linearGradient>
            </defs>
            <path d="M0 20 L35 20 M50 20 L100 20" stroke="url(#lineGradient)" stroke-width="0.4" fill="none"/>
            <path d="M0 40 L20 40 L25 45 L45 45 L50 40 L100 40" stroke="url(#lineGradient)" stroke-width="0.4" fill="none"/>
            <path d="M0 60 L15 60 L20 55 L30 55 L35 60 L100 60" stroke="url(#lineGradient)" stroke-width="0.4" fill="none"/>
            <path d="M0 80 L50 80 M65 80 L100 80" stroke="url(#lineGradient)" stroke-width="0.4" fill="none"/>
            <path d="M20 0 L20 35 M20 50 L20 100" stroke="url(#lineGradient)" stroke-width="0.4" fill="none"/>
            <path d="M40 0 L40 18 L45 23 L45 43 L40 48 L40 100" stroke="url(#lineGradient)" stroke-width="0.4" fill="none"/>
            <path d="M60 0 L60 58 L65 63 L65 78 L60 83 L60 100" stroke="url(#lineGradient)" stroke-width="0.4" fill="none"/>
            <path d="M80 0 L80 65 M80 75 L80 100" stroke="url(#lineGradient)" stroke-width="0.4" fill="none"/>
        </svg>

        <main class="main-card">
            <div class="title-container">
                <h1>Smart Expense Tracker API</h1>
            </div>
            
            <p class="description">
                A REST API for tracking personal expenses &mdash; add, list, filter, and total your spending.
            </p>
            
            <div class="status-badge">
                <span class="status-dot"></span>
                SYSTEM ONLINE
            </div>

            <div class="telemetry-ticker" id="clock">
                SYS_UPTIME: INITIALIZING...
            </div>
            
            <a href="/docs" class="docs-button">
                View API Docs <span>&rarr;</span>
            </a>
            
            <div class="footer-meta">
                ENVIRONMENT: FASTAPI 0.110.0 // PYTHON 3.12 // API VERSION: 1.0.0
            </div>
        </main>

        <script>
            // Simple live clock ticker for professional telemetry look
            function updateClock() {
                const now = new Date();
                const timeString = now.toUTCString().split(' ')[4] + ' UTC';
                document.getElementById('clock').innerText = 'SYS_TIME: ' + timeString + ' // MEMORY_STORE: ACTIVE';
            }
            setInterval(updateClock, 1000);
            updateClock();
        </script>
    </body>
    </html>
    """
@app.post("/expenses", response_model=Expense, status_code=status.HTTP_201_CREATED, tags=["expenses"])
def add_expense(expense: ExpenseCreate) -> Expense:
    """Add a new expense. The server assigns the id."""
    return store.add(expense)

@app.get("/expenses", response_model=list[Expense], tags=["expenses"])
def list_expenses(category: str | None = None) -> list[Expense]:
    """List all expenses."""
    if category is not None:
        return store.filter_by_category(category)
    return store.list_all()

@app.get("/expenses/summary/total", response_model=TotalResponse, tags=["summary"])
def get_total() -> TotalResponse:
    """Get the overall total of all expenses."""
    return TotalResponse(total=store.total())

@app.get("/expenses/summary/by-category", response_model=CategoryTotalsResponse, tags=["summary"])
def get_totals_by_category() -> CategoryTotalsResponse:
    """Get totals broken down by category."""
    return CategoryTotalsResponse(totals_by_category=store.totals_by_category())

@app.get("/expenses/{expense_id}", response_model=Expense, tags=["expenses"])
def get_expense(expense_id: int) -> Expense:
    """Fetch a single expense by id."""
    expense = store.get(expense_id)
    if expense is None:
        raise HTTPException(status_code=404, detail=f"Expense {expense_id} not found")
    return expense

@app.delete("/expenses/{expense_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["expenses"])
def delete_expense(expense_id: int) -> None:
    """Delete an expense by id. Returns 404 if it doesn't exist."""
    deleted = store.delete(expense_id)
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Expense {expense_id} not found")
    return None

--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
4) TESTS-test suite
1.__init__.py tests.
Packages Without __init__.py Work Automatically: Directories like src/ and tests/ can now be treated as packages or test suites without needing an __init__.py file inside them. Python will automatically recognize them as long as they contain valid .py modules (like main.py, schemas.py, or test_expenses.py).

How Imports Still Work: When you run commands like uvicorn src.main:app or execute pytest, Python looks at your project root and can resolve modules inside src/ directly as an importable package path.

When __init__.py Is Needed: You only strictly need an __init__.py if you want to execute package-level initialization code, define package-level variables, or control what gets imported when someone uses from src import *. For a clean, lightweight REST API assignment, omitting them completely breaks nothing and keeps the codebase minimal.

--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
2.test_expenses.py
#To run your automated test suite and verify everything passes cleanly on our local machine before pushing to GitHub, simply run : pytest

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
