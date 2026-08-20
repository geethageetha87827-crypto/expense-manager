"""
Simple text-based menu for the Expense Manager.

Reuses the exact same ExpenseManager backend as app.py. This file mainly
demonstrates loops, conditional branching, and input validation/exception
handling in a straightforward, terminal-friendly way.
"""

from expense_tracker.manager import ExpenseManager
from expense_tracker.models import VALID_CATEGORIES
from expense_tracker.exceptions import ExpenseError

MENU = """
==== Personal Expense Manager (CLI) ====
1. Add expense
2. View all expenses
3. Search expenses
4. Filter by category
5. Sort expenses
6. Show summary (totals by category/month)
7. Delete expense
8. Export to CSV
0. Exit
"""


def prompt_amount():
    while True:
        raw = input("Amount: ").strip()
        try:
            return float(raw)
        except ValueError:
            print("Please enter a valid number (e.g. 250.50).")


def prompt_category():
    print("Categories:", ", ".join(VALID_CATEGORIES))
    return input("Category: ").strip()


def add_expense(manager):
    date_str = input("Date (YYYY-MM-DD): ").strip()
    category = prompt_category()
    amount = prompt_amount()
    description = input("Description (optional): ").strip()
    try:
        expense = manager.add_expense(date_str, category, amount, description)
        print(f"Added: {expense}")
    except ExpenseError as e:
        print(f"Error: {e}")


def view_all(manager):
    expenses = manager.get_all()
    if not expenses:
        print("No expenses recorded yet.")
        return
    for e in expenses:
        print(e)


def search(manager):
    keyword = input("Search keyword: ").strip()
    results = manager.search(keyword)
    if not results:
        print("No matches found.")
    for e in results:
        print(e)


def filter_category(manager):
    category = prompt_category()
    results = manager.filter_by_category(category)
    if not results:
        print("No expenses in that category.")
    for e in results:
        print(e)


def sort_expenses(manager):
    key = input("Sort by (date/amount/category): ").strip().lower()
    reverse = input("Descending? (y/n): ").strip().lower() == "y"
    try:
        results = manager.sort_by(key, reverse=reverse)
        for e in results:
            print(e)
    except ValueError as e:
        print(f"Error: {e}")


def show_summary(manager):
    print(f"\nTotal spending: ₹{manager.total_spending():.2f}")
    print("\nBy category:")
    for cat, amount in manager.spending_by_category().items():
        print(f"  {cat:<15} ₹{amount:.2f}")
    print("\nBy month:")
    for month, amount in manager.spending_by_month().items():
        print(f"  {month:<10} ₹{amount:.2f}")


def delete_expense(manager):
    expense_id = input("Enter expense ID to delete: ").strip()
    try:
        manager.delete_expense(expense_id)
        print("Deleted.")
    except ExpenseError as e:
        print(f"Error: {e}")


def export_csv(manager):
    path = input("Export filename (e.g. expenses.csv): ").strip() or "expenses.csv"
    try:
        manager.export_csv(path)
        print(f"Exported to {path}")
    except ExpenseError as e:
        print(f"Error: {e}")


def main():
    manager = ExpenseManager(filepath="data/expenses.json")

    actions = {
        "1": add_expense,
        "2": view_all,
        "3": search,
        "4": filter_category,
        "5": sort_expenses,
        "6": show_summary,
        "7": delete_expense,
        "8": export_csv,
    }

    while True:
        print(MENU)
        choice = input("Choose an option: ").strip()
        if choice == "0":
            print("Goodbye!")
            break
        action = actions.get(choice)
        if action:
            action(manager)
        else:
            print("Invalid option, try again.")


if __name__ == "__main__":
    main()
