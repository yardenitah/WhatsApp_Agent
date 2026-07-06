# tools/contacts.py
from langchain_core.tools import tool

import db


@tool
def save_phone_numbers(phone_numbers: list[str], saved_date: str) -> str:
    """Saves phone number(s) mentioned by the user. If the message contains several numbers, pass them all in a single call as a list. saved_date must be in YYYY-MM-DD format (use today's date unless the user specified otherwise)."""
    db.add_phone_numbers(phone_numbers, saved_date)
    return f"נשמרו {len(phone_numbers)} מספרים בתאריך {saved_date}"


@tool
def list_phone_numbers(query_date: str) -> str:
    """Returns phone numbers saved on a specific date. query_date must be in YYYY-MM-DD format."""
    numbers = db.get_phone_numbers_by_date(query_date)
    if not numbers:
        return f"לא נשמרו מספרי טלפון בתאריך {query_date}"
    return "\n".join(numbers)


TOOLS = [save_phone_numbers, list_phone_numbers]
