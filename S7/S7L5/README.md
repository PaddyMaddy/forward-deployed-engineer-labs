# PostgreSQL and MySQL Schemas, Transactions and Indexes: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Design a normalized schema and keep data correct when several users write at the same time.

## What's inside
| Folder / file | What it is |
|---|---|
| `data/` | Flat spreadsheet export (sample) |
| `schema_postgres.sql` | Normalized schema, PostgreSQL |
| `schema_mysql.sql` | The same schema, MySQL 9.7 / 8.4 |
| `seed_mysql.sql` | Sample customers and contracts for the two MySQL sessions |
| `normalize.py` | Loads the flat file into the normalized tables |
| `concurrency.py` | Lost update, FOR UPDATE, atomic update, deadlock |
| `pgtemp.py` | Throwaway PostgreSQL |
| `conftest.py` | pytest fixture |
| `test_schema_and_concurrency.py` | Tests for normalization and concurrency |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Joins, Aggregations, CTEs and Window Functions in PostgreSQL"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Have a PostgreSQL: your own server or `docker run -d -p 5432:5432 -e POSTGRES_PASSWORD=change-me postgres:18` and then `DATABASE_URL=postgresql://postgres:change-me@localhost:5432/postgres`, or nothing at all: with the embedded-postgres package installed, `pgtemp.py` starts a temporary server by itself.

## Steps (same order as the video)
1. Look at the flat CSV and list its problems.
2. Read the PostgreSQL schema, then run `python normalize.py`.
3. Compare the MySQL schema (and load it if you have MySQL).
4. Run `python concurrency.py` and read each experiment in the code.
5. Run `pytest -q`.

## Expected output
```
customers            3 rows
contacts             5 rows
tickets              6 rows
tags                 6 rows
ticket_tags          9 rows
support_contracts    3 rows

1. lost update:        balance 8.00 (expected 6.00: one agent's 2 hours vanished)
2. SELECT FOR UPDATE:  balance 6.00 (B waited 0.5 s for A's lock)
3. atomic UPDATE:      balance 6.00 (guard refused 7 hours; CheckViolation: new row for relation "support_contracts" violates check constraint "support_contracts_hours_left_check")
4. deadlock:
   A: DeadlockDetected: deadlock detected
   B committed
   retry with ordered locks: done in 1 attempt(s)

(MySQL 9.7.4, two sessions)
B waited 0.5 s, then read 8.00
balance 6.00
A committed
B: ERROR 1213: Deadlock found when trying to get lock; try restarting transaction
```

## Troubleshooting
- No PostgreSQL: set DATABASE_URL or pip install embedded-postgres -> Install the requirements (embedded-postgres is in them) or point DATABASE_URL at a server you have
- Windows: initdb 'Permission denied' when running as Administrator -> Run from a normal user account (PostgreSQL refuses to run with admin rights)
- Which session gets the deadlock error changes between runs -> Normal: the one that waits longest detects it; your retry code must handle either

## Try it yourself
- Run experiment 1 with `isolation_level=REPEATABLE READ` on both connections: what happens to B's write?
- Add a `ticket_events` audit table and fill it in the same transaction as each update.

## What this lab covers
Design a normalized schema and keep data correct when several users write at the same time.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. PostgreSQL (starts its own database unless DATABASE_URL is set)
2. MySQL (needs a MySQL server, e.g. docker run -d -p 3306:3306 -e MYSQL_ROOT_PASSWORD=change-me mysql:9.7)
3. Two MySQL sessions: the row lock
4. Two MySQL sessions: the deadlock
5. Corrections (use these instead)

See `CHANGES.md` for what was corrected compared with the first version of these files.
