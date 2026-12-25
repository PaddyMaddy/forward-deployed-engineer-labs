"""Create the schema and load the sample data into DATABASE_URL (or a temporary PostgreSQL), then print a KPI tour.

    python load_data.py            # one-off tour with a temporary database
    python load_data.py --serve    # same, then run the API on http://127.0.0.1:8000 until Ctrl+C
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import psycopg

import pgtemp

HERE = Path(__file__).parent


def load(url: str) -> None:
    with psycopg.connect(url, autocommit=True) as c:
        c.execute("SET TIME ZONE 'UTC'")
        c.execute((HERE / "sql" / "schema.sql").read_text(encoding="utf-8"))
        c.execute((HERE / "sql" / "seed.sql").read_text(encoding="utf-8"))


def tour() -> None:
    from fastapi.testclient import TestClient

    from analytics.api import app
    client = TestClient(app)
    for path in ("/health", "/kpis/backlog?as_of=2026-11-30T00:00:00Z", "/kpis/sla?as_of=2026-11-30T00:00:00Z&days=30",
                 "/kpis/mttr", "/customers/top?as_of=2026-11-30T00:00:00Z&days=30&limit=3",
                 "/kpis/backlog?as_of=2026-11-30T00:00:00Z"):
        r = client.get(path)
        print(f"GET {path}  ->  {r.status_code} X-Cache={r.headers.get('X-Cache', '-')}")
        print("   ", r.json())


if __name__ == "__main__":
    with pgtemp.server() as url:
        if url is None:
            raise SystemExit("No PostgreSQL: set DATABASE_URL or pip install embedded-postgres")
        os.environ["DATABASE_URL"] = url
        load(url)
        tour()
        if "--serve" in sys.argv:
            import uvicorn
            uvicorn.run("analytics.api:app", host="127.0.0.1", port=int(os.getenv("PORT", "8000")))
