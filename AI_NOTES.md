#AI Usage Notes(AI_NOTES.md)
1.Which parts of the code were AI-generated vs. written by you?
-->AI-Generated: 
   The baseline structural scaffolding for FastAPI routing (`main.py`) and Pydantic data validation schemas (`schemas.py`).
-->Hand-Written:
   The thread-safe in-memory store (`storage.py`) utilizing Python dictionaries with state isolation and sequential ID generation.
   The automated pytest test suite (`test_expenses.py`) covering edge cases, filtering logic, and summary aggregations.

2.What you validated, tested, or changed in the AI's output, and why?
Test Isolation & State Reset: Integrated explicit pytest fixtures (`autouse=True`) to clear and reset the in-memory store before and after every single test run, preventing data leakage                     and test interdependence.
Case-Insensitive Filtering: Enhanced the category query-parameter logic to convert strings to lowercase, ensuring users can filter seamlessly regardless of input casing (e.g., matching "Food", "FOOD", and "food").
HTTP Status Codes: Configured explicit and precise status codes such as `201 Created` for resource creation and `204 No Content` for deletions to adhere strictly to REST architectural standards.

3.Any AI suggestion you decided not to use, and why?
External Relational Database (SQLite/PostgreSQL): Rejected because the assignment explicitly allowed in-memory storage, keeping the application lightweight, dependency-free, and rapid to evaluate without setup overhead.
Heavy Frontend Frameworks (React/Vue): Rejected because the core scope of the project requires a pure REST API backend paired with automated test suites rather than a full-stack web interface.