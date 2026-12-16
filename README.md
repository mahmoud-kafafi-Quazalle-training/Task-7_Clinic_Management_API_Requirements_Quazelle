# Clinic Management API — SQLAlchemy continuation

Based on the existing `appointments-management` branch (specialties, doctors, patients, appointments).
The original router/controller/service/repository structure and HTTP paths are retained.

## Setup (PowerShell, inside this folder)

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8001
```

Open http://127.0.0.1:8001/docs.

The default database is `data/clinic.sqlite3`. `DATABASE_URL` can override it.
The sqlalchemy-integration branch continues appointments-management. The original feature
branches remain separate. GitHub Actions runs the regression tests and migration checks.

## Existing databases

The initial migration is for a **new, empty database**. Do not apply it to an existing legacy database
or stamp an existing database without verifying its schema. Keep a backup of an existing SQLite file.
To try this version alongside existing data, use a new file:

```powershell
$env:DATABASE_URL = "sqlite:///./data/clinic-sqlalchemy.sqlite3"
.\.venv\Scripts\python.exe -m alembic upgrade head
```

Set the same URL when starting the server. Old data is not automatically imported.
Dates/times remain ISO strings in persistence to preserve the previous service contracts and slot normalization.
Pydantic request/response schemas still validate date/time types.

## Changes

- Declarative ORM models replace plain entity classes.
- Repositories use Session, select, add, commit, refresh and delete rather than raw sqlite3 SQL.
- One request-scoped Session is supplied with Depends; layers for a request share that Session.
- Session closes after use, and failed writes roll back.
- Database foreign keys and unique slot constraints protect relationships and overlapping appointments.
- Alembic owns schema creation. Startup no longer silently creates tables.
- One-to-Many relationships are part of the clinic models.
- Standalone One-to-One/Many-to-Many examples are in `examples/relationship_demo.py`; they use a separate in-memory database.
- Existing Postman collections are retained.

## Tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe examples/relationship_demo.py
.\.venv\Scripts\python.exe -m alembic check
```

Tests use temporary databases: CRUD, nested filters, missing references, invalid inputs,
appointment conflicts, delete restrictions, ORM relationship traversal, persistence across sessions,
rollback recovery, migration upgrades/downgrades and model/schema drift.

Local validation during preparation: Python syntax compilation succeeded. Runtime tests could not run:
SQLAlchemy/Alembic/httpx are missing and pip downloads failed with DNS/network errors.
The presence of tests is not evidence that they passed.

## Later schema changes

1. Edit a model.
2. Run `python -m alembic revision --autogenerate -m "describe change"`.
3. Review upgrade/downgrade, especially data preservation and renames.
4. Run `python -m alembic upgrade head`.
5. Run tests and `python -m alembic check`.

`python -m alembic downgrade -1` runs the previous revision's downgrade.
The initial revision's downgrade **drops clinic tables**; use downgrade tests only on disposable data.

## Reading order

Start with `docs/SQLALCHEMY_AR.md`, then:
`app/database.py`, models, repositories, `app/dependencies.py`, routers and migrations.

## Official references

- https://docs.sqlalchemy.org/en/20/orm/quickstart.html
- https://docs.sqlalchemy.org/en/20/orm/session_basics.html
- https://docs.sqlalchemy.org/en/20/orm/basic_relationships.html
- https://fastapi.tiangolo.com/tutorial/dependencies/dependencies-with-yield/
- https://alembic.sqlalchemy.org/en/latest/tutorial.html
- https://alembic.sqlalchemy.org/en/latest/autogenerate.html

## Beginner reading guide

Start with docs/BEGINNER_WALKTHROUGH_AR.md. Each method has a short English comment.
Repositories use explicit model fields and separate steps, without Generic, TypeVar or dynamic attribute updates.
