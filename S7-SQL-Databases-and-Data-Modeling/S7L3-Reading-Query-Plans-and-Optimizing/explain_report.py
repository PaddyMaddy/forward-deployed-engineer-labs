"""Run the slow queries before and after the fixes and print what the planner did.

    python explain_report.py            (uses DATABASE_URL, or starts a temporary PostgreSQL with pgtemp.py)

Reads the JSON form of EXPLAIN (ANALYZE, BUFFERS) so the report is the same shape on every machine. Times differ
between machines; plan shapes and buffer counts are what to compare.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import psycopg

import pgtemp

HERE = Path(__file__).parent
Q3_FIXED = ("SELECT count(*) FROM tickets_big WHERE opened_at >= timestamptz '2026-06-15 00:00+00' "
            "AND opened_at < timestamptz '2026-06-16 00:00+00'")


def statements(path: Path) -> list[str]:
    text = re.sub(r"--[^\n]*", "", path.read_text(encoding="utf-8"))
    return [s.strip() for s in text.split(";") if s.strip()]


def plan(conn: psycopg.Connection, sql: str) -> dict:
    (doc,) = conn.execute("EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) " + sql).fetchone()
    doc = doc if isinstance(doc, list) else json.loads(doc)
    top = doc[0]

    def scans(node: dict) -> list[str]:
        here = [node["Node Type"] + (f" ({node['Index Name']})" if "Index Name" in node else "")] if "Scan" in node["Node Type"] else []
        return here + [s for child in node.get("Plans", []) for s in scans(child)]

    root = top["Plan"]
    return {"scan": " + ".join(scans(root)), "ms": round(top["Execution Time"], 2),
            "buffers": root.get("Shared Hit Blocks", 0) + root.get("Shared Read Blocks", 0), "rows": root["Actual Rows"]}


def report(url: str) -> list[tuple[str, str, dict, dict]]:
    with psycopg.connect(url, autocommit=True) as conn:
        for s in statements(HERE / "make_big_table.sql"):
            conn.execute(s)
        slow = statements(HERE / "slow_queries.sql")
        before = [plan(conn, q) for q in slow]
        for s in statements(HERE / "fixes.sql"):
            conn.execute(s)
        after = [plan(conn, q) for q in slow[:2] + [Q3_FIXED]]
    return [(f"Q{i}", "", b, a) for i, (b, a) in enumerate(zip(before, after), 1)]


def main() -> None:
    with pgtemp.server() as url:
        if url is None:
            raise SystemExit("No PostgreSQL: set DATABASE_URL or pip install embedded-postgres")
        rows = report(url)
    for name, _, b, a in rows:
        print(f"{name}  before: {b['scan']}  ({b['buffers']} buffers, {b['ms']} ms, {b['rows']} rows)")
        print(f"    after:  {a['scan']}  ({a['buffers']} buffers, {a['ms']} ms, {a['rows']} rows)")


if __name__ == "__main__":
    main()
