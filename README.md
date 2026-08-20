# Personal Expense Manager

A Python application to record, track, and analyze personal expenses, with both a
web dashboard (Streamlit) and a command-line interface, backed by a shared,
independently-testable business logic layer.

## Problem Statement

Most people track spending inconsistently — a mix of memory, bank SMS alerts,
and scattered notes — which makes it hard to know where money actually goes
each month or to stay within a budget. There is no simple, local, free tool
that lets a person quickly log an expense and immediately see a breakdown of
their spending by category and by month.

## Objective

Build a functional Python application that lets a user:
- Record expenses with a date, category, amount, and description
- Validate input so bad data (negative amounts, malformed dates, empty
  categories) never corrupts the records
- Search, filter, and sort recorded expenses
- View summarized spending (by category, by month, against a budget)
- Persist data between sessions
- Export/import data as CSV for use in other tools

## Features

- **Add expense** — with full input validation (date format, positive amount,
  non-empty category)
- **View all expenses** — in a sortable, filterable table
- **Search** — case-insensitive keyword search across description/category
- **Filter** — by category, or by date range
- **Sort** — by date, amount, or category, ascending or descending
- **Dashboard** — total spend, this-month spend, pie chart by category, bar
  chart by month
- **Budget tracker** — set a monthly budget and see a progress bar / overspend
  warning
- **Delete / update** an existing expense
- **CSV export and import**
- **JSON persistence** — data survives app restarts
- **Two front ends** — a Streamlit web UI (`app.py`) and a terminal menu
  (`cli.py`) — both built on the exact same backend module, demonstrating
  modular design
- **Custom exceptions** for precise error handling (`InvalidAmountError`,
  `InvalidDateError`, `InvalidCategoryError`, `ExpenseNotFoundError`,
  `StorageError`)
- **Unit tests** covering normal, invalid, boundary, duplicate, and
  persistence scenarios

## Technologies Used

- Python 3.10+
- Streamlit (web UI)
- Pandas (tabular display)
- Plotly (charts)
- `json` / `csv` / `datetime` / `uuid` / `collections` (standard library)
- `unittest` (testing)

## Installation / Setup Instructions

```bash
# 1. Clone or download this project, then move into it
cd expense_manager2

# 2. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt
```

## How to Run the Project

**Web UI (Streamlit):**
```bash
streamlit run app.py
```
Opens at `http://localhost:8501` in your browser.

**Command-line interface:**
```bash
python cli.py
```

**Run the tests:**
```bash
python -m unittest discover tests -v
```

## Project Structure

```
expense_manager2/
├── app.py                     # Streamlit web UI
├── cli.py                     # Terminal menu UI (same backend as app.py)
├── expense_tracker/
│   ├── __init__.py
│   ├── models.py               # Expense class (OOP + validation)
│   ├── manager.py              # ExpenseManager class (CRUD, persistence,
│   │                           #   search/filter/sort, aggregation, CSV)
│   └── exceptions.py           # Custom exception hierarchy
├── data/
│   └── expenses.json           # Created automatically at first run
├── tests/
│   ├── __init__.py
│   └── test_manager.py         # 15 unit tests
├── requirements.txt
├── README.md
└── PROJECT_REPORT.md
```

## Testing Details

15 automated unit tests in `tests/test_manager.py`, run with `unittest`.
They cover:
- **Normal cases**: adding a valid expense, deleting an existing one,
  searching, sorting, category/total summaries
- **Invalid input**: negative amount, non-numeric amount, malformed date,
  empty category
- **Boundary case**: amount exactly `0` (must be rejected — amounts must be
  strictly greater than zero)
- **Missing data**: deleting a non-existent expense id, searching with no
  matches
- **Duplicate handling**: two identical expenses still get distinct ids and
  are both retained
- **Persistence**: data written by one `ExpenseManager` instance is correctly
  reloaded by a fresh instance pointed at the same file (simulates an app
  restart)

Run them with:
```bash
python -m unittest discover tests -v
```
All 15 currently pass.

Manual testing was also performed by running both `app.py` and `cli.py`,
adding/searching/filtering/deleting expenses, exporting CSV, and restarting
the app to confirm data persisted.

## Limitations

- Single-user only — no login/accounts, all data lives in one local JSON file
- No multi-currency support (amounts are treated as a single currency, ₹ in
  the UI labels)
- Budget tracking is per-session (not saved as part of the persisted data)
- Deployed (Streamlit Community Cloud) instances may lose data when the app
  sleeps/restarts, since the free tier does not guarantee persistent disk
  storage — fine for a demo, not for production use

## Future Improvements

- Move persistence to a real database (SQLite/PostgreSQL) for reliability on
  cloud deployments
- Multi-user support with authentication
- Recurring expenses / scheduled reminders
- Multi-currency support with conversion rates
- Editable budget history stored alongside expenses
- Export to PDF reports
- REST API layer so the same backend could power a mobile app
