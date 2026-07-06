# db.py
import sqlite3

DB_PATH = "assistant.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def init_db():
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            expense_date TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS phone_numbers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            phone_number TEXT NOT NULL,
            saved_date TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS conversation_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            phone_number TEXT NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()


def add_expense(amount: float, category: str, expense_date: str) -> None:
    conn = get_connection()
    conn.execute(
        "INSERT INTO expenses (amount, category, expense_date) VALUES (?, ?, ?)",
        (amount, category, expense_date),
    )
    conn.commit()
    conn.close()


def add_phone_numbers(phone_numbers: list[str], saved_date: str) -> None:
    records = []
    for number in phone_numbers:
        records.append((number, saved_date))

    conn = get_connection()
    conn.executemany(
        "INSERT INTO phone_numbers (phone_number, saved_date) VALUES (?, ?)",
        records,
    )
    conn.commit()
    conn.close()


def get_phone_numbers_by_date(saved_date: str) -> list[str]:
    conn = get_connection()
    rows = conn.execute(
        "SELECT phone_number FROM phone_numbers WHERE saved_date = ?",
        (saved_date,),
    ).fetchall()
    conn.close()

    numbers = []
    for row in rows:
        numbers.append(row[0])
    return numbers


def add_conversation_message(phone_number: str, role: str, content: str) -> None:
    conn = get_connection()
    conn.execute(
        "INSERT INTO conversation_messages (phone_number, role, content) VALUES (?, ?, ?)",
        (phone_number, role, content),
    )
    conn.commit()
    conn.close()


def get_conversation_history(phone_number: str, limit: int = 20) -> list[tuple[str, str]]:
    conn = get_connection()
    rows = conn.execute(
        "SELECT role, content FROM conversation_messages WHERE phone_number = ? ORDER BY id DESC LIMIT ?",
        (phone_number, limit),
    ).fetchall()
    conn.close()

    history = []
    for row in rows:
        print(f" 💬💬💬: {row}\n")
        history.append((row[0], row[1]))
    history.reverse()
    return history
