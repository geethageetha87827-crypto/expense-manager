"""
Unit tests for the Expense Manager backend.

Run with:  python -m unittest discover tests
or:        python -m pytest tests/

Covers: normal operation, invalid input, boundary values, duplicates,
missing data, and persistence across manager instances.
"""

import unittest
import os
import tempfile

from expense_tracker.manager import ExpenseManager
from expense_tracker.exceptions import (
    InvalidAmountError,
    InvalidDateError,
    InvalidCategoryError,
    ExpenseNotFoundError,
)


class TestExpenseManager(unittest.TestCase):

    def setUp(self):
        # Use a fresh temp file for every test so tests don't interfere with each other.
        fd, self.temp_path = tempfile.mkstemp(suffix=".json")
        os.close(fd)
        os.remove(self.temp_path)  # start with no file - manager should create it fresh
        self.manager = ExpenseManager(filepath=self.temp_path)

    def tearDown(self):
        if os.path.exists(self.temp_path):
            os.remove(self.temp_path)

    # ---------------- Normal cases ----------------

    def test_add_valid_expense(self):
        expense = self.manager.add_expense("2026-08-15", "Food", 250.50, "Lunch")
        self.assertEqual(len(self.manager.get_all()), 1)
        self.assertEqual(expense.amount, 250.50)
        self.assertEqual(expense.category, "Food")

    def test_delete_existing_expense(self):
        expense = self.manager.add_expense("2026-08-15", "Food", 100)
        self.manager.delete_expense(expense.id)
        self.assertEqual(len(self.manager.get_all()), 0)

    def test_search_finds_matching_description(self):
        self.manager.add_expense("2026-08-01", "Food", 300, "Grocery shopping")
        self.manager.add_expense("2026-08-02", "Transport", 50, "Bus ticket")
        results = self.manager.search("grocery")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].description, "Grocery shopping")

    def test_sort_by_amount_ascending(self):
        self.manager.add_expense("2026-08-01", "Food", 300)
        self.manager.add_expense("2026-08-02", "Transport", 50)
        self.manager.add_expense("2026-08-03", "Rent", 5000)
        sorted_expenses = self.manager.sort_by("amount")
        amounts = [e.amount for e in sorted_expenses]
        self.assertEqual(amounts, sorted(amounts))

    def test_total_and_category_summary(self):
        self.manager.add_expense("2026-08-01", "Food", 100)
        self.manager.add_expense("2026-08-02", "Food", 150)
        self.manager.add_expense("2026-08-03", "Transport", 50)
        self.assertEqual(self.manager.total_spending(), 300)
        summary = self.manager.spending_by_category()
        self.assertEqual(summary["Food"], 250)
        self.assertEqual(summary["Transport"], 50)

    # ---------------- Invalid input / boundary cases ----------------

    def test_add_expense_with_negative_amount_raises(self):
        with self.assertRaises(InvalidAmountError):
            self.manager.add_expense("2026-08-15", "Food", -50)

    def test_add_expense_with_zero_amount_raises(self):
        # Boundary case: 0 is not a valid amount, must be > 0.
        with self.assertRaises(InvalidAmountError):
            self.manager.add_expense("2026-08-15", "Food", 0)

    def test_add_expense_with_invalid_date_raises(self):
        with self.assertRaises(InvalidDateError):
            self.manager.add_expense("15-08-2026", "Food", 100)  # wrong format

    def test_add_expense_with_empty_category_raises(self):
        with self.assertRaises(InvalidCategoryError):
            self.manager.add_expense("2026-08-15", "", 100)

    def test_add_expense_with_non_numeric_amount_raises(self):
        with self.assertRaises(InvalidAmountError):
            self.manager.add_expense("2026-08-15", "Food", "abc")

    # ---------------- Missing data / not-found cases ----------------

    def test_delete_nonexistent_expense_raises(self):
        with self.assertRaises(ExpenseNotFoundError):
            self.manager.delete_expense("does-not-exist")

    def test_search_with_no_matches_returns_empty_list(self):
        self.manager.add_expense("2026-08-01", "Food", 100, "Lunch")
        results = self.manager.search("nonexistent keyword")
        self.assertEqual(results, [])

    # ---------------- Duplicate handling ----------------

    def test_duplicate_expenses_get_unique_ids(self):
        # Same date/category/amount/description added twice should still
        # be tracked as two separate entries with different ids.
        e1 = self.manager.add_expense("2026-08-01", "Food", 100, "Coffee")
        e2 = self.manager.add_expense("2026-08-01", "Food", 100, "Coffee")
        self.assertNotEqual(e1.id, e2.id)
        self.assertEqual(len(self.manager.get_all()), 2)

    # ---------------- Persistence ----------------

    def test_data_persists_across_manager_instances(self):
        self.manager.add_expense("2026-08-01", "Food", 100, "Lunch")
        # Simulate restarting the app: create a brand-new manager pointed
        # at the same file and confirm the data is still there.
        reloaded = ExpenseManager(filepath=self.temp_path)
        self.assertEqual(len(reloaded.get_all()), 1)
        self.assertEqual(reloaded.get_all()[0].description, "Lunch")

    def test_filter_by_category_returns_only_matching(self):
        self.manager.add_expense("2026-08-01", "Food", 100)
        self.manager.add_expense("2026-08-02", "Transport", 50)
        results = self.manager.filter_by_category("food")  # case-insensitive
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].category, "Food")


if __name__ == "__main__":
    unittest.main()
