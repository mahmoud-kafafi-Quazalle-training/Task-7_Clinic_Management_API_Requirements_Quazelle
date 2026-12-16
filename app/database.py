from pathlib import Path

from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker


# All table models inherit from this class.
class Base(DeclarativeBase):
    pass


# Keep the database inside the project's data folder.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATABASE_FOLDER = PROJECT_ROOT / "data"
DATABASE_FOLDER.mkdir(exist_ok=True)

DATABASE_FILE = DATABASE_FOLDER / "clinic-sqlalchemy.sqlite3"


# Set the database file and SQLite connection settings.
engine = create_engine(
    "sqlite:///" + DATABASE_FILE.as_posix(),
    connect_args={"check_same_thread": False},
)


# Check foreign keys whenever SQLite opens a connection.
def enable_foreign_keys(connection, record):
    cursor = connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


event.listen(engine, "connect", enable_foreign_keys)


# Create a factory for database sessions.
SessionLocal = sessionmaker(
    bind=engine,
    expire_on_commit=False,
)


# Open a session, undo failed work, and close the session.
def get_db():
    db = SessionLocal()

    try:
        yield db
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()