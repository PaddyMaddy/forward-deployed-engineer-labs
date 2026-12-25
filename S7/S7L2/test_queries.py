"""Run schema, seed and every query file against PostgreSQL and check the answers shown in the video."""
import re
from pathlib import Path

import psycopg
import pytest

HERE = Path(__file__).parent


def results(conn, path):
    """Execute each statement of a .sql file; return the rows of every SELECT/WITH statement."""
    text = re.sub(r"--[^\n]*", "", (HERE / path).read_text(encoding="utf-8"))
    out = []
    for stmt in filter(None, (s.strip() for s in text.split(";"))):
        cur = conn.execute(stmt)
        if cur.description:
            out.append(cur.fetchall())
    return out


@pytest.fixture(scope="module")
def conn(pg_url):
    with psycopg.connect(pg_url, autocommit=True) as c:
        c.execute("SET TIME ZONE 'UTC'")
        results(c, "schema.sql")
        results(c, "seed.sql")
        yield c


def test_filter_sort(conn):
    (rows,) = results(conn, "queries/01_filter_sort.sql")
    assert [(r[0], r[1]) for r in rows] == [(1015, "P1"), (1018, "P1"), (1017, "P2")]


def test_joins(conn):
    open_work, never = results(conn, "queries/02_joins.sql")
    assert [r[2] for r in open_work] == ["Paddy", "Jordan Lee (sample)", "(unassigned)", "Alex Rivera (sample)", "(unassigned)", "Maddy"]
    assert never == [(6, "Kite Logistics (sample)")]


def test_aggregations(conn):
    (rows,) = results(conn, "queries/03_aggregations.sql")
    assert [(r[0], r[1], r[2], str(r[3])) for r in rows] == [
        ("access", 6, 4, "19.6"), ("network", 5, 4, "8.5"), ("hardware", 4, 3, "53.9"), ("payroll", 3, 2, "16.9")]


def test_subquery_and_ctes(conn):
    busy, weekly = results(conn, "queries/04_subqueries_ctes.sql")
    assert busy == [("Acme Retail (sample)", 5), ("Lone Star Foods (sample)", 5)]
    assert [(str(w[0]), w[1], w[2], int(w[3])) for w in weekly] == [
        ("2026-11-02", 7, 3, 43), ("2026-11-09", 5, 3, 60), ("2026-11-16", 2, 1, 50), ("2026-11-23", 6, 3, 50)]


def test_window_functions(conn):
    latest, ranks, gaps = results(conn, "queries/05_window_functions.sql")
    assert [(r[0], r[1]) for r in latest] == [(1, 1020), (2, 1019), (3, 1017), (4, 1016), (5, 1018)]
    assert ranks == [("Maddy", 4, 1), ("Paddy", 4, 1), ("Alex Rivera (sample)", 3, 3), ("Jordan Lee (sample)", 3, 3)]
    assert [r[3] for r in gaps] == [1, 2, 3, 4, 5]
    assert gaps[0][4] is None and str(gaps[1][4]) == "2 days, 2:55:00"
