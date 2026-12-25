# Joins, Aggregations, CTEs and Window Functions in PostgreSQL: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Answer real support questions with SQL: filtering, joins, aggregation, subqueries, CTEs and window functions.

## What's inside
| Folder / file | What it is |
|---|---|
| `schema.sql` | Tables: customers, agents, tickets |
| `seed.sql` | Sample data (fictional) |
| `queries/` | Filter and sort |
| `pgtemp.py` | Starts a throwaway PostgreSQL (or uses DATABASE_URL) |
| `conftest.py` | pytest fixture: the database |
| `test_queries.py` | Checks every answer shown in the video |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Python Core: Data Structures, Functions, Files, JSON and Errors" (Python basics) is enough; no SQL needed before this lecture

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Have a PostgreSQL: your own server or `docker run -d -p 5432:5432 -e POSTGRES_PASSWORD=change-me postgres:18` and then `DATABASE_URL=postgresql://postgres:change-me@localhost:5432/postgres`, or nothing at all: with the embedded-postgres package installed, `pgtemp.py` starts a temporary server by itself.

## Steps (same order as the video)
1. Start PostgreSQL and load schema.sql and seed.sql.
2. Run the five query files in order and read each result.
3. Change a query (for example the HAVING limit) and predict the result before you run it.
4. Run `pytest -q`.

## Expected output
```
 ticket_id | priority |   status    | category |       opened_at
-----------+----------+-------------+----------+------------------------
      1015 | P1       | in_progress | network  | 2026-11-26 07:05:00+00
      1018 | P1       | open        | hardware | 2026-11-27 10:30:00+00
      1017 | P2       | open        | payroll  | 2026-11-27 09:00:00+00
(3 rows)

 category | tickets | resolved | avg_hours_to_resolve
----------+---------+----------+----------------------
 access   |       6 |        4 |                 19.6
 network  |       5 |        4 |                  8.5
 hardware |       4 |        3 |                 53.9
 payroll  |       3 |        2 |                 16.9
(4 rows)

         name         | resolved | rnk
----------------------+----------+-----
 Maddy                |        4 |   1
 Paddy                |        4 |   1
 Alex Rivera (sample) |        3 |   3
 Jordan Lee (sample)  |        3 |   3
(4 rows)
```

## Troubleshooting
- No PostgreSQL: set DATABASE_URL or pip install embedded-postgres -> Install the requirements (embedded-postgres is in them) or point DATABASE_URL at a server you have
- Windows: initdb 'Permission denied' when running as Administrator -> Run from a normal user account (PostgreSQL refuses to run with admin rights)
- Times show -06 (or another offset) instead of +00 -> Your session time zone differs: `SET TIME ZONE 'UTC';` (the tests do this)

## Try it yourself
- Use dense_rank() instead of rank() in 05 and compare the agent ranking.
- Write the anti-join with LEFT JOIN ... WHERE t.ticket_id IS NULL and compare the plans with EXPLAIN.

## What this lab covers
Answer real support questions with SQL: filtering, joins, aggregation, subqueries, CTEs and window functions.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Start a database (skip if you have DATABASE_URL)
2. Load and query (second terminal; use the psql path printed above if psql is not on PATH)
3. Check
4. Corrections (use these instead)

See `CHANGES.md` for what was corrected compared with the first version of these files.
