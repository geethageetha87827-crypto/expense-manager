"""
ExpenseManager: the core business-logic class.

Handles CRUD operations, JSON persistence, CSV export/import, searching,
filtering, sorting, and summary/aggregation of expenses. Kept independent
of any UI (Streamlit / CLI) so both front ends can reuse it — this is the
"modular programming" backbone of the project.
"""

import json
import csv
import os
from datetime import datetime
from collections import defaultdict

from expense_tracker.models import Expense
from expense_tracker.exceptions import (
    ExpenseNotFoundError,
    StorageError,
)


class ExpenseManager:
    def __init__(self, filepath="data/expenses.json"):
        self.filepath = filepath
        self.expenses = []  # list of Expense objects
        self._ensure_data_dir()
        self.load()

    # ---------------------------------------------------------------
    # Persistence (file handling / JSON)
    # ---------------------------------------------------------------

    def _ensure_data_dir(self):
        directory = os.path.dirname(self.filepath)
        if directory and not os.path.exists(directory):
            os.makedirs(directory, exist_ok=True)

    def load(self):
        """Load expenses from the JSON file. Starts empty if file is missing/corrupt."""
        if not os.path.exists(self.filepath):
            self.expenses = []
            return

        try:
            with open(self.filepath, "r", encoding="utf-8") as f:
                raw = json.load(f)
            self.expenses = [Expense.from_dict(item) for item in raw]
        except json.JSONDecodeError:
            # Corrupt file - don't crash the app, start fresh but warn the caller.
            self.expenses = []
            raise StorageError(f"Data file '{self.filepath}' is corrupted and could not be read.")
        except OSError as e:
            raise StorageError(f"Could not read data file: {e}")

    def save(self):
        """Persist current expenses to the JSON file."""
        try:
            with open(self.filepath, "w", encoding="utf-8") as f:
                json.dump([e.to_dict() for e in self.expenses], f, indent=2)
        except OSError as e:
            raise StorageError(f"Could not save data: {e}")

    # ---------------------------------------------------------------
    # CRUD
    # ---------------------------------------------------------------

    def add_expense(self, date, category, amount, description=""):
        """Create, validate, store, and persist a new expense. Returns the Expense."""
        expense = Expense(date=date, category=category, amount=amount, description=description)
        self.expenses.append(expense)
        self.save()
        return expense

    def delete_expense(self, expense_id):
        for e in self.expenses:
            if e.id == expense_id:
                self.expenses.remove(e)
                self.save()
                return True
        raise ExpenseNotFoundError(f"No expense found with id '{expense_id}'.")

    def update_expense(self, expense_id, **fields):
        """Update one or more fields of an existing expense (date/category/amount/description)."""
        existing = self.get_by_id(expense_id)
        data = existing.to_dict()
        data.update(fields)
        updated = Expense.from_dict(data)  # re-validates everything
        index = self.expenses.index(existing)
        self.expenses[index] = updated
        self.save()
        return updated

    def get_by_id(self, expense_id):
        for e in self.expenses:
            if e.id == expense_id:
                return e
        raise ExpenseNotFoundError(f"No expense found with id '{expense_id}'.")

    def get_all(self):
        return list(self.expenses)

    # ---------------------------------------------------------------
    # Search / filter / sort
    # ---------------------------------------------------------------

    def search(self, keyword):
        """Case-insensitive substring search across description and category."""
        keyword = keyword.lower().strip()
        return [
            e for e in self.expenses
            if keyword in e.description.lower() or keyword in e.category.lower()
        ]

    def filter_by_category(self, category):
        return [e for e in self.expenses if e.category.lower() == category.lower()]

    def filter_by_date_range(self, start_date, end_date):
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d")
        result = []
        for e in self.expenses:
            e_date = datetime.strptime(e.date, "%Y-%m-%d")
            if start <= e_date <= end:
                result.append(e)
        return result

    def sort_by(self, key="date", reverse=False):
        """key can be 'date', 'amount', or 'category'."""
        valid_keys = {"date", "amount", "category"}
        if key not in valid_keys:
            raise ValueError(f"Cannot sort by '{key}'. Choose from {valid_keys}.")
        return sorted(self.expenses, key=lambda e: getattr(e, key), reverse=reverse)

    # ---------------------------------------------------------------
    # Aggregation / summaries
    # ---------------------------------------------------------------

    def total_spending(self):
        return round(sum(e.amount for e in self.expenses), 2)

    def spending_by_category(self):
        totals = defaultdict(float)
        for e in self.expenses:
            totals[e.category] += e.amount
        return {cat: round(amount, 2) for cat, amount in totals.items()}

    def spending_by_month(self):
        totals = defaultdict(float)
        for e in self.expenses:
            month_key = e.date[:7]  # "YYYY-MM"
            totals[month_key] += e.amount
        return dict(sorted(totals.items()))

    def monthly_total(self, year_month):
        """year_month like '2026-08'."""
        return round(sum(e.amount for e in self.expenses if e.date.startswith(year_month)), 2)

    def daily_total(self, date_str):
        """Total spent on one specific date, e.g. '2026-08-20'."""
        return round(sum(e.amount for e in self.expenses if e.date == date_str), 2)

    def daily_totals(self):
        """Dict of {date: total_amount} for every date that has expenses, sorted by date."""
        totals = defaultdict(float)
        for e in self.expenses:
            totals[e.date] += e.amount
        return {d: round(amount, 2) for d, amount in sorted(totals.items())}

    # ---------------------------------------------------------------
    # CSV export / import
    # ---------------------------------------------------------------

    def export_csv(self, filepath):
        try:
            with open(filepath, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=["id", "date", "category", "description", "amount"])
                writer.writeheader()
                for e in self.expenses:
                    writer.writerow(e.to_dict())
        except OSError as e:
            raise StorageError(f"Could not export CSV: {e}")

    def import_csv(self, filepath):
        """Import expenses from a CSV file (same columns as export_csv)."""
        imported = 0
        skipped = 0
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    try:
                        expense = Expense(
                            date=row["date"],
                            category=row["category"],
                            amount=row["amount"],
                            description=row.get("description", ""),
                        )
                        self.expenses.append(expense)
                        imported += 1
                    except Exception:
                        skipped += 1  # bad row - skip, don't crash the whole import
            self.save()
        except OSError as e:
            raise StorageError(f"Could not read CSV file: {e}")
        return imported, skipped
