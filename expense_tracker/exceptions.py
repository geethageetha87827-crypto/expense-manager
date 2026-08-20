"""
Custom exception hierarchy for the Expense Manager.

Using dedicated exception classes (instead of generic ValueError/Exception
everywhere) makes error handling explicit and lets calling code decide
exactly which failure it wants to catch.
"""


class ExpenseError(Exception):
    """Base class for all expense-manager-related errors."""
    pass


class InvalidAmountError(ExpenseError):
    """Raised when an expense amount is missing, non-numeric, or <= 0."""
    pass


class InvalidDateError(ExpenseError):
    """Raised when a date string is not in YYYY-MM-DD format."""
    pass


class InvalidCategoryError(ExpenseError):
    """Raised when a category is empty or not a valid string."""
    pass


class ExpenseNotFoundError(ExpenseError):
    """Raised when an operation references an expense id that doesn't exist."""
    pass


class StorageError(ExpenseError):
    """Raised when reading from or writing to the data file fails."""
    pass
