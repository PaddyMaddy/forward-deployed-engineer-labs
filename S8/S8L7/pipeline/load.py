"""Stage the curated rows, upsert them into the curated table, and reconcile with the CRM system of record."""
from __future__ import annotations

import polars as pl
import psycopg

COLUMNS = ["account_id", "name", "state", "zip", "email", "credit_limit", "status", "created", "last_contact_utc"]


def upsert(conn: psycopg.Connection, df: pl.DataFrame) -> int:
    conn.execute("""CREATE TABLE IF NOT EXISTS crm.accounts_curated (
                        account_id text PRIMARY KEY, name text NOT NULL, state char(2) NOT NULL, zip char(5) NOT NULL, email text,
                        credit_limit numeric(12,2), status text NOT NULL, created date NOT NULL, last_contact_utc timestamptz,
                        loaded_at timestamptz NOT NULL DEFAULT now())""")
    conn.execute("CREATE TEMP TABLE stage (LIKE crm.accounts_curated INCLUDING DEFAULTS) ON COMMIT DROP")
    with conn.cursor().copy(f"COPY stage ({', '.join(COLUMNS)}) FROM STDIN") as copy:
        for row in df.select(COLUMNS).iter_rows():
            copy.write_row(row)
    cur = conn.execute(f"""INSERT INTO crm.accounts_curated ({', '.join(COLUMNS)})
                           SELECT {', '.join(COLUMNS)} FROM stage
                           ON CONFLICT (account_id) DO UPDATE SET
                             {', '.join(f'{c} = EXCLUDED.{c}' for c in COLUMNS[1:])}, loaded_at = now()""")
    return cur.rowcount


def reconcile(conn: psycopg.Connection) -> list[tuple]:
    return conn.execute("""
        SELECT coalesce(s.account_id, c.account_id) AS account_id,
               CASE WHEN c.account_id IS NULL THEN 'missing_in_extract'
                    WHEN s.account_id IS NULL THEN 'not_in_crm'
                    ELSE 'differs: ' || concat_ws(', ',
                         CASE WHEN s.name IS DISTINCT FROM c.name THEN 'name' END,
                         CASE WHEN s.state IS DISTINCT FROM c.state THEN 'state' END,
                         CASE WHEN s.zip IS DISTINCT FROM c.zip THEN 'zip' END,
                         CASE WHEN s.email IS DISTINCT FROM c.email THEN 'email' END,
                         CASE WHEN s.credit_limit IS DISTINCT FROM c.credit_limit THEN 'credit_limit' END,
                         CASE WHEN s.status IS DISTINCT FROM c.status THEN 'status' END) END AS issue
        FROM crm.accounts s FULL JOIN crm.accounts_curated c USING (account_id)
        WHERE c.account_id IS NULL OR s.account_id IS NULL
           OR (s.name, s.state, s.zip, s.email, s.credit_limit, s.status)
               IS DISTINCT FROM (c.name, c.state, c.zip, c.email, c.credit_limit, c.status)
        ORDER BY 1""").fetchall()
