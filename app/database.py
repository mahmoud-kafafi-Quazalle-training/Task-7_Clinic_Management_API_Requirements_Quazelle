"""Engine and one Session per request; schema changes belong to Alembic."""
import os
from collections.abc import Iterator
from pathlib import Path
from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATABASE_PATH = PROJECT_ROOT / "data" / "clinic.sqlite3"
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{DATABASE_PATH.as_posix()}")


# الخطوة 1: كل موديلات الجداول ترث من Base لتتجمع تعريفاتها في metadata.
class Base(DeclarativeBase):
    pass


def build_engine(url: str) -> Engine:
    if url.startswith("sqlite"):
        # SQLite needs its parent directory and per-connection FK enforcement.
        from sqlalchemy.engine import make_url
        database = make_url(url).database
        if database and database != ":memory:":
            Path(database).parent.mkdir(parents=True, exist_ok=True)
    engine = create_engine(
        url,
        connect_args={"check_same_thread": False} if url.startswith("sqlite") else {},
    )
    if engine.dialect.name == "sqlite":
        @event.listens_for(engine, "connect")
        def enable_foreign_keys(connection, record):
            cursor = connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()
    return engine


# الخطوة 2: Engine يدير الوصول للقاعدة، وSessionLocal مصنع جلسات الطلبات.
engine = build_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


# الخطوة 3: Depends تستخدم هذه الدالة للحصول على جلسة تغلق بعد استخدامها.
def get_db() -> Iterator[Session]:
    # A Session is never shared globally between requests.
    with SessionLocal() as db:
        try:
            yield db
        except Exception:
            db.rollback()
            raise


def initialize_database() -> None:
    """Teaching/test helper only. Application startup uses Alembic, not this."""
    import app.models  # Register every table before create_all.
    Base.metadata.create_all(engine)
