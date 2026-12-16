from sqlalchemy import create_engine, event
from app.database import enable_foreign_keys


# Create an isolated SQLite engine for a test.
def create_test_engine(url):
    engine = create_engine(url, connect_args={"check_same_thread": False})
    event.listen(engine, "connect", enable_foreign_keys)
    return engine
