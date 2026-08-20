"""
Data model for a single expense record.

Demonstrates object-oriented programming: encapsulation of an expense's
fields and behaviour (validation, dict/JSON conversion, readable string form)
inside one class instead of passing raw dictionaries around everywhere.
"""

from datetime import datetime
import uuid

from expense_tracker.exceptions import (
    InvalidAmountError,
    InvalidDateError,
    InvalidCategoryError,
)

DATE_FORMAT = "%Y-%m-%d"

VALID_CATEGORIES = [
    "Food", "Transport", "Rent", "Utilities", "Entertainment",
    "Shopping", "Health", "Education", "Other",
]


class Expense:
    """Represents a single expense entry."""

    def __init__(self, date, category, amount, description="", expense_id=None):
        self.id = expense_id or uuid.uuid4().hex[:8]
        self.date = self._validate_date(date)
        self.category = self._validate_category(category)
        self.amount = self._validate_amount(amount)
        self.description = description.strip() if description else ""

    # ---------- validation (input validation + exception handling) ----------

    @staticmethod
    def _validate_date(date_str):
        try:
            datetime.strptime(str(date_str), DATE_FORMAT)
        except (ValueError, TypeError):
            raise InvalidDateError(
                f"'{date_str}' is not a valid date. Expected format: YYYY-MM-DD."
            )
        return str(date_str)

    @staticmethod
    def _validate_category(category):
        if not category or not isinstance(category, str) or not category.strip():
            raise InvalidCategoryError("Category cannot be empty.")
        return category.strip().title()

    @staticmethod
    def _validate_amount(amount):
        try:
            amount = float(amount)
        except (ValueError, TypeError):
            raise InvalidAmountError(f"'{amount}' is not a valid number.")
        if amount <= 0:
            raise InvalidAmountError("Amount must be greater than 0.")
        return round(amount, 2)

    # ---------- conversion helpers (for JSON / CSV persistence) ----------

    def to_dict(self):
        return {
            "id": self.id,
            "date": self.date,
            "category": self.category,
            "description": self.description,
            "amount": self.amount,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            date=data["date"],
            category=data["category"],
            amount=data["amount"],
            description=data.get("description", ""),
            expense_id=data.get("id"),
        )

    def __str__(self):
        return f"[{self.id}] {self.date} | {self.category:<12} | ₹{self.amount:>10.2f} | {self.description}"

    def __repr__(self):
        return f"Expense({self.to_dict()})"
