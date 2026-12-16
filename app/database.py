"""Database settings and a separate Session for each request."""
import os
import sqlite3
from collections.abc import Iterator
from pathlib import Path

from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine, make_url
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATABASE_PATH = PROJECT_ROOT / "data" / "clinic.sqlite3"
DEFAULT_DATABASE_URL = "sqlite:///" + DATABASE_PATH.as_posix()
DATABASE_URL = os.getenv("DATABASE_URL", DEFAULT_DATABASE_URL)


class Base(DeclarativeBase):
    """All database models inherit from this class."""
    pass


# Turn on foreign key checks for each new SQLite connection.
def enable_foreign_keys(connection: sqlite3.Connection, record: object) -> None:
    cursor = connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


# Create an Engine using the database address and its settings.
def build_engine(url: str) -> Engine:
    connection_settings = {}

    if url.startswith("sqlite"):
        database_file = make_url(url).database

        if database_file and database_file != ":memory:":
            database_folder = Path(database_file).parent
            database_folder.mkdir(parents=True, exist_ok=True)

        connection_settings["check_same_thread"] = False

    database_engine = create_engine(url, connect_args=connection_settings)

    if database_engine.dialect.name == "sqlite":
        event.listen(database_engine, "connect", enable_foreign_keys)

    return database_engine


engine = build_engine(DATABASE_URL)

# This is a factory. Call SessionLocal() to create a Session.
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


# Give the request a Session, then close it when the work is done.
def get_db() -> Iterator[Session]:
    db = SessionLocal()

    try:
        yield db
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


# Create missing tables for learning and tests. The app uses Alembic.
def initialize_database() -> None:
    import app.models
    Base.metadata.create_all(engine)
