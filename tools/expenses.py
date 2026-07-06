# tools/expenses.py
from langchain_core.tools import tool

import db


@tool
def log_expense(amount: float, category: str, expense_date: str) -> str:
    """Saves a user expense. expense_date must be in YYYY-MM-DD format (use today's date unless the user specified otherwise)."""
    db.add_expense(amount, category, expense_date)
    return f'נשמר: {amount} ש"ח על {category} בתאריך {expense_date}'


TOOLS = [log_expense]
