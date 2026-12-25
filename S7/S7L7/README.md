# SQLAlchemy, Alembic Migrations and Fixing N+1 Queries: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Work with a database from Python like a production team: typed ORM models, reviewed migrations, no N+1 queries, stable pagination.

## What's inside
| Folder / file | What it is |
|---|---|
| `pyproject.toml` | Project and pytest settings |
| `servicedesk/` | Package |
| `alembic.ini` | Alembic settings |
| `migrations/` | Alembic environment |
| `demo_n_plus_one.py` | The demo script |
| `pgtemp.py` | Throwaway PostgreSQL |
| `tests/` | Fixtures: SQLite and PostgreSQL |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Joins, Aggregations, CTEs and Window Functions in PostgreSQL"
- The lecture "A Typed, Packaged Python Project with uv, mypy and Logging" (classes)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Read the models and the engine settings.
2. Run the migrations and print the SQL of 0002.
3. Run `alembic check`.
4. Run the demo and compare the statement counts.
5. Run the tests.

## Expected output
```
tables: agents, alembic_version, customers, tickets
naive (lazy load)       51 SQL statements    52.8 ms  P1 tickets: 50
fixed (selectinload)     2 SQL statements     9.6 ms  P1 tickets: 50
keyset pages of open tickets: [25, 25, 16]

$ alembic upgrade 0001:0002 --sql
BEGIN;
-- Running upgrade 0001 -> 0002
ALTER TABLE tickets ADD COLUMN sla_due_at TIMESTAMP WITH TIME ZONE;
UPDATE tickets SET sla_due_at = opened_at + CASE priority
                          WHEN 'P1' THEN interval '4 hours'  WHEN 'P2' THEN interval '8 hours'
                          WHEN 'P3' THEN interval '72 hours' ELSE interval '120 hours' END;
ALTER TABLE tickets ALTER COLUMN sla_due_at SET NOT NULL;
UPDATE alembic_version SET version_num='0002' WHERE alembic_version.version_num = '0001';
COMMIT;
```

## Troubleshooting
- sqlite: Cannot add a NOT NULL column -> That is why env.py uses render_as_batch for SQLite and 0002 adds the column as NULL first
- alembic check reports differences -> A model changed without a migration: run `alembic revision --autogenerate`, read the result, then upgrade
- DetachedInstanceError after the session closed -> Load what you need inside the session (selectinload) or keep expire_on_commit=False as db.py does

## Try it yourself
- Use joinedload instead of selectinload and count the statements.
- Rewrite page_open_tickets with OFFSET and measure page 50 on 100,000 tickets.

## What this lab covers
Work with a database from Python like a production team: typed ORM models, reviewed migrations, no N+1 queries, stable pagination.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Migrations
2. Demo and tests
3. New migration after changing a model
4. Corrections (use these instead)

See `CHANGES.md` for what was corrected compared with the first version of these files.
