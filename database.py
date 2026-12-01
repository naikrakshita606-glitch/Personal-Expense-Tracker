"""SQLite functions for storing and retrieving expense tracker transactions."""

from contextlib import closing, contextmanager
import sqlite3
from pathlib import Path


DATABASE_PATH = Path(__file__).resolve().parent / "expenses.db"


@contextmanager
def _database_connection():
    """Open a database connection and always commit or close it."""
    with closing(sqlite3.connect(DATABASE_PATH)) as connection:
        with connection:
            yield connection


def initialize_database():
    """Create the transactions table if it does not already exist."""
    with _database_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                type TEXT NOT NULL CHECK (type IN ('income', 'expense')),
                amount_cents INTEGER NOT NULL CHECK (amount_cents > 0),
                category TEXT NOT NULL,
                description TEXT NOT NULL DEFAULT '',
                transaction_date TEXT NOT NULL DEFAULT CURRENT_DATE
            )
            """
        )


def add_transaction(transaction_type, amount_cents, category, description=""):
    """Save an income or expense transaction and return its database ID."""
    with _database_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO transactions (type, amount_cents, category, description)
            VALUES (?, ?, ?, ?)
            """,
            (transaction_type, amount_cents, category, description),
        )
        return cursor.lastrowid


def get_all_transactions():
    """Return all transactions, newest first."""
    with _database_connection() as connection:
        return connection.execute(
            """
            SELECT id, type, amount_cents, category, description, transaction_date
            FROM transactions
            ORDER BY transaction_date DESC, id DESC
            """
        ).fetchall()


def get_transactions_by_category(category):
    """Return transactions whose category matches, ignoring letter case."""
    with _database_connection() as connection:
        return connection.execute(
            """
            SELECT id, type, amount_cents, category, description, transaction_date
            FROM transactions
            WHERE LOWER(category) = LOWER(?)
            ORDER BY transaction_date DESC, id DESC
            """,
            (category,),
        ).fetchall()


def get_total_by_type(transaction_type):
    """Return the total amount in cents for income or expenses."""
    with _database_connection() as connection:
        result = connection.execute(
            """
            SELECT COALESCE(SUM(amount_cents), 0)
            FROM transactions
            WHERE type = ?
            """,
            (transaction_type,),
        ).fetchone()
        return result[0]


def get_balance():
    """Return available balance in cents (income minus expenses)."""
    return get_total_by_type("income") - get_total_by_type("expense")


def delete_transaction(transaction_id):
    """Delete a transaction by ID and return whether a row was deleted."""
    with _database_connection() as connection:
        cursor = connection.execute(
            "DELETE FROM transactions WHERE id = ?",
            (transaction_id,),
        )
        return cursor.rowcount > 0
