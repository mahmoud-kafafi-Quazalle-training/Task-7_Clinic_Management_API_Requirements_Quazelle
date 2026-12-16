from alembic import context
from app.database import Base, engine
import app.models

target_metadata = Base.metadata


# Write migration SQL without opening a database connection.
def run_migrations_offline():
    context.configure(url=engine.url, target_metadata=target_metadata, literal_binds=True, render_as_batch=engine.dialect.name == "sqlite")
    with context.begin_transaction():
        context.run_migrations()


# Apply migrations using a database connection.
def run_migrations_online():
    with engine.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata, render_as_batch=engine.dialect.name == "sqlite", compare_type=True)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
