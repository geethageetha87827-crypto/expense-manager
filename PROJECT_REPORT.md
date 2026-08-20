# Project Report: Personal Expense Manager

## 1. Problem Understanding

People often lose track of day-to-day spending because there's friction
between "spending money" and "recording that you spent it." The goal was to
remove that friction with a lightweight tool: quick entry, immediate
validation, and an at-a-glance summary of where money goes — without
requiring a server, account, or external service.

## 2. Proposed Approach

The application was designed around a clear separation of concerns:

1. **Model layer** (`models.py`) — a single `Expense` class responsible for
   representing one expense and validating its own data on construction.
2. **Business logic layer** (`manager.py`) — an `ExpenseManager` class
   responsible for everything that operates on a *collection* of expenses:
   persistence, search, filter, sort, and aggregation.
3. **Presentation layer** — two independent front ends (`app.py` for the web,
   `cli.py` for the terminal) that only call into `ExpenseManager` and never
   touch the file system or validation logic directly.

This layering means the core logic can be unit-tested completely independent
of any UI, and a new front end (e.g. a REST API) could be added later without
touching the business logic at all.

## 3. Implementation

- **Data structures**: expenses are stored as a `list` of `Expense` objects
  in memory, serialized to a `list` of `dict`s for JSON persistence.
  Aggregation methods (`spending_by_category`, `spending_by_month`) build
  `dict`s using `collections.defaultdict` to group amounts by key.
- **OOP**: `Expense` encapsulates its own validation (`_validate_date`,
  `_validate_amount`, `_validate_category`) and conversion logic
  (`to_dict`/`from_dict`), so no other part of the codebase needs to know
  what a "valid" expense looks like. `ExpenseManager` encapsulates all
  operations on the collection.
- **Exception handling**: a custom exception hierarchy
  (`ExpenseError` → `InvalidAmountError`, `InvalidDateError`,
  `InvalidCategoryError`, `ExpenseNotFoundError`, `StorageError`) lets calling
  code catch precisely what it expects, instead of bare `except Exception`.
  Both `app.py` and `cli.py` catch `ExpenseError` at the UI boundary and
  display a friendly message rather than crashing.
- **File handling**: expenses persist as JSON (`json.load`/`json.dump`) so
  data survives restarts; a separate CSV export/import path
  (`csv.DictWriter`/`csv.DictReader`) allows interoperability with
  spreadsheets.
- **Search / filter / sort**: implemented with plain Python — list
  comprehensions and loops for search/filter, and `sorted()` with a `key=`
  lambda for sorting by date, amount, or category.
- **Input validation**: every user-facing entry point (Streamlit form, CLI
  prompts) either constrains input at the widget level (e.g. `number_input`
  with `min_value=0.0`) or explicitly re-validates via the `Expense` class,
  which is the single source of truth for what counts as valid.

## 4. Important Technical Decisions

- **JSON over SQLite for storage**: chosen deliberately (over a database) to
  keep the file-handling requirement explicit and the project dependency-free
  and inspectable — you can open `data/expenses.json` in any text editor.
- **Two front ends sharing one backend**: added specifically to demonstrate
  that the business logic is properly modular and UI-agnostic, not just
  "code that happens to be in a function."
- **Custom exceptions instead of generic ones**: makes error handling in the
  UI layer explicit (`except ExpenseError`) instead of relying on broad
  `except Exception` blocks that could hide real bugs.
- **`@st.cache_resource` for the manager in Streamlit**: ensures the app
  doesn't reload the JSON file from disk on every single interaction/rerun.

## 5. Testing Performed

15 automated unit tests (`unittest`) covering normal, invalid, boundary,
duplicate, and persistence scenarios (see README's Testing Details section
for the full breakdown). All 15 pass.

In addition, manual exploratory testing was performed on both front ends:
adding expenses with valid and invalid data, searching/filtering/sorting in
the UI, exporting to CSV and re-importing it, deleting entries, and
restarting the app to confirm the JSON file correctly restored prior data.

## 6. Challenges Encountered and Solutions

- **Challenge**: keeping the UI code from silently swallowing bad input.
  **Solution**: pushed all validation into the `Expense` class itself so it's
  impossible to construct an invalid expense object regardless of which UI
  created it; UIs only need to catch `ExpenseError`.
- **Challenge**: avoiding duplicate/inconsistent logic between the Streamlit
  app and the CLI. **Solution**: both call the identical `ExpenseManager`
  instance methods — no business logic is duplicated in either front end.
- **Challenge**: making tests independent of each other and of any real data
  file. **Solution**: each test uses a fresh temporary JSON file created in
  `setUp` and removed in `tearDown`, so tests never interfere with each other
  or with real user data.
- **Challenge**: corrupt/missing data files shouldn't crash the whole app.
  **Solution**: `ExpenseManager.load()` treats a missing file as "start
  empty" and raises a specific `StorageError` on a corrupted file, which the
  UI catches and reports cleanly.

## 7. Future Scope

See the README's "Future Improvements" section — the most impactful next
steps would be moving to a real database for reliable cloud persistence and
adding multi-user support.
