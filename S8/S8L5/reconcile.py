"""Reconcile the validated extract with the system of record (billing, PostgreSQL) at three levels:
totals, per-day totals, and row by row (missing, extra, different)."""
from __future__ import annotations

import polars as pl
import psycopg

RECON_SQL = {
    "totals": """
        SELECT 'system_of_record' AS side, count(*) AS rows, sum(hours) AS hours FROM billing.time_entries
        UNION ALL
        SELECT 'extract', count(*), sum(hours) FROM staging_time_entries""",
    "by_day": """
        SELECT coalesce(s.entry_date, x.entry_date) AS day, s.hours AS sor_hours, x.hours AS extract_hours
        FROM (SELECT entry_date, sum(hours) AS hours FROM billing.time_entries GROUP BY entry_date) s
        FULL JOIN (SELECT entry_date, sum(hours) AS hours FROM staging_time_entries GROUP BY entry_date) x USING (entry_date)
        WHERE s.hours IS DISTINCT FROM x.hours
        ORDER BY day""",
    "rows": """
        SELECT coalesce(s.entry_id, x.entry_id) AS entry_id,
               CASE WHEN x.entry_id IS NULL THEN 'missing_in_extract'
                    WHEN s.entry_id IS NULL THEN 'not_in_system_of_record'
                    ELSE 'different' END AS issue,
               s.hours AS sor_hours, x.hours AS extract_hours
        FROM billing.time_entries s
        FULL JOIN staging_time_entries x USING (entry_id)
        WHERE s.entry_id IS NULL OR x.entry_id IS NULL
           OR (s.ticket_id, s.agent, s.hours, s.entry_date) IS DISTINCT FROM (x.ticket_id, x.agent, x.hours, x.entry_date)
        ORDER BY entry_id""",
}


def stage(conn: psycopg.Connection, df: pl.DataFrame) -> int:
    conn.execute("""CREATE TEMP TABLE IF NOT EXISTS staging_time_entries
                    (entry_id text, ticket_id integer, agent text, hours numeric(5,2), entry_date date)""")
    conn.execute("TRUNCATE staging_time_entries")
    with conn.cursor().copy("COPY staging_time_entries FROM STDIN") as copy:     # fastest bulk load
        for row in df.select("entry_id", "ticket_id", "agent", "hours", "entry_date").iter_rows():
            copy.write_row(row)
    return conn.execute("SELECT count(*) FROM staging_time_entries").fetchone()[0]


def reconcile(conn: psycopg.Connection) -> dict[str, list[tuple]]:
    return {name: conn.execute(sql).fetchall() for name, sql in RECON_SQL.items()}
