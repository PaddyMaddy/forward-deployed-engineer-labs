# An Enterprise Data Analytics API with SQL and Python: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Deliver a small but real analytics service: schema, SQL, indexes, API, validation, cache and tests.

## What's inside
| Folder / file | What it is |
|---|---|
| `pyproject.toml` | Project, dependencies, pytest settings |
| `analytics/` | Package |
| `sql/` | Schema and indexes |
| `load_data.py` | Load data, KPI tour, optional server |
| `docs/` | Design notes and ERD |
| `pgtemp.py` | Throwaway PostgreSQL |
| `tests/` | Fixtures |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "Joins, Aggregations, CTEs and Window Functions in PostgreSQL", "Reading Query Plans and Optimizing Slow Queries", "SQLAlchemy, Alembic Migrations and Fixing N+1 Queries", "MongoDB Documents and Redis Caching"
- FastAPI basics are taught separately: here the API is kept small

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Have a PostgreSQL: your own server or `docker run -d -p 5432:5432 -e POSTGRES_PASSWORD=change-me postgres:18` and then `DATABASE_URL=postgresql://postgres:change-me@localhost:5432/postgres`, or nothing at all: with the embedded-postgres package installed, `pgtemp.py` starts a temporary server by itself.

## Steps (same order as the video)
1. Read the design notes.
2. Read the schema and the KPI queries.
3. Read the API code.
4. Run the tour, then the server, and call it with curl and /docs.
5. Run the tests.

## Expected output
```
GET /health  ->  200 X-Cache=-
    {'status': 'ok', 'database': '18.6'}
GET /kpis/backlog?as_of=2026-11-30T00:00:00Z  ->  200 X-Cache=MISS
    [{'priority': 'P1', 'open_tickets': 2, 'avg_age_hours': '75.2'}, {'priority': 'P2', 'open_tickets': 1, 'avg_age_hours': '63.0'}, {'priority': 'P3', 'open_tickets': 2, 'avg_age_hours': '50.0'}, {'priority': 'P4', 'open_tickets': 1, 'avg_age_hours': '32.8'}]
GET /kpis/sla?as_of=2026-11-30T00:00:00Z&days=30  ->  200 X-Cache=MISS
    [{'team': 'End-User Computing', 'tickets': 4, 'breached': 3, 'breach_pct': '75.0'}, {'team': 'Unassigned', 'tickets': 2, 'breached': 1, 'breach_pct': '50.0'}, {'team': 'Identity and Access', 'tickets': 4, 'breached': 1, 'breach_pct': '25.0'}, {'team': 'Network Operations', 'tickets': 5, 'breached': 1, 'breach_pct': '20.0'}, {'team': 'Service Desk', 'tickets': 5, 'breached': 1, 'breach_pct': '20.0'}]
GET /kpis/mttr  ->  200 X-Cache=MISS
    [{'category': 'general', 'resolved': 1, 'mttr_hours': '94.0', 'p90_hours': '94.0'}, {'category': 'hardware', 'resolved': 3, 'mttr_hours': '53.9', 'p90_hours': '78.7'}, {'category': 'access', 'resolved': 4, 'mttr_hours': '19.6', 'p90_hours': '37.3'}, {'category': 'payroll', 'resolved': 2, 'mttr_hours': '16.9', 'p90_hours': '23.8'}, {'category': 'network', 'resolved': 4, 'mttr_hours': '8.5', 'p90_hours': '18.2'}]
GET /customers/top?as_of=2026-11-30T00:00:00Z&days=30&limit=3  ->  200 X-Cache=MISS
    [{'name': 'Acme Retail (sample)', 'tickets': 5, 'rank': 1}, {'name': 'Lone Star Foods (sample)', 'tickets': 5, 'rank': 1}, {'name': 'Blue Harbor Bank (sample)', 'tickets': 4, 'rank': 3}]
GET /kpis/backlog?as_of=2026-11-30T00:00:00Z  ->  200 X-Cache=HIT
```

## Troubleshooting
- No PostgreSQL: set DATABASE_URL or pip install embedded-postgres -> Install the requirements (embedded-postgres is in them) or point DATABASE_URL at a server you have
- Windows: initdb 'Permission denied' when running as Administrator -> Run from a normal user account (PostgreSQL refuses to run with admin rights)
- Numbers change from run to run -> Pass as_of: without it the KPIs use the current time
- X-Cache is always MISS -> Each process has its own in-memory cache unless REDIS_URL points at a shared Redis

## Try it yourself
- Add /kpis/backlog/by-team using a LEFT JOIN to agents.
- Add an ETag header from a hash of the JSON and answer 304 when it matches.

## What this lab covers
Deliver a small but real analytics service: schema, SQL, indexes, API, validation, cache and tests.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Tour and server
2. With your own services
3. Tests

See `CHANGES.md` for what was corrected compared with the first version of these files.
