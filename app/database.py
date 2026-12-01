import sqlite3
from contextlib import closing, contextmanager
from pathlib import Path

DATABASE_PATH = Path(__file__).resolve().parent.parent / "data" / "clinic.sqlite3"


@contextmanager
def database_transaction():
    # SQLite's context manager commits or rolls back. closing closes the connection.
    with closing(sqlite3.connect(DATABASE_PATH)) as connection:
        with connection:
            yield connection


def initialize_database() -> None:
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    with database_transaction() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS specialties (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT NOT NULL
            )
        """)
