"""Load the flat spreadsheet export into the normalized PostgreSQL schema, in one transaction.

    python normalize.py            (DATABASE_URL, or a temporary PostgreSQL started by pgtemp.py)
"""
from __future__ import annotations

import csv
from pathlib import Path

import psycopg

import pgtemp

HERE = Path(__file__).parent


def load(conn: psycopg.Connection, csv_path: Path = HERE / "data" / "flat_tickets.csv") -> dict[str, int]:
    conn.execute((HERE / "schema_postgres.sql").read_text(encoding="utf-8"))
    with conn.transaction():                                   # all rows or none
        for r in csv.DictReader(csv_path.open(encoding="utf-8", newline="")):
            (customer_id,) = conn.execute(
                """INSERT INTO customers (name, state, tier) VALUES (%s, %s, %s)
                   ON CONFLICT (name) DO UPDATE SET state = EXCLUDED.state RETURNING customer_id""",
                (r["customer_name"], r["customer_state"], r["customer_tier"])).fetchone()
            (contact_id,) = conn.execute(
                """INSERT INTO contacts (customer_id, name, email) VALUES (%s, %s, %s)
                   ON CONFLICT (lower(email)) DO UPDATE SET name = EXCLUDED.name RETURNING contact_id""",
                (customer_id, r["contact_name"], r["contact_email"].strip().lower())).fetchone()
            conn.execute("INSERT INTO tickets VALUES (%s, %s, %s, %s, %s)",
                         (r["ticket_id"], contact_id, r["opened_on"], r["priority"], r["hours_logged"]))
            for tag in filter(None, (t.strip().lower() for t in r["tags"].split(";"))):
                (tag_id,) = conn.execute("""INSERT INTO tags (name) VALUES (%s)
                                            ON CONFLICT (name) DO UPDATE SET name = EXCLUDED.name RETURNING tag_id""", (tag,)).fetchone()
                conn.execute("INSERT INTO ticket_tags VALUES (%s, %s) ON CONFLICT DO NOTHING", (r["ticket_id"], tag_id))
        conn.execute("INSERT INTO support_contracts SELECT customer_id, 10.00 FROM customers")
    return {t: conn.execute(f"SELECT count(*) FROM {t}").fetchone()[0]
            for t in ("customers", "contacts", "tickets", "tags", "ticket_tags", "support_contracts")}


def main() -> None:
    with pgtemp.server() as url:
        if url is None:
            raise SystemExit("No PostgreSQL: set DATABASE_URL or pip install embedded-postgres")
        with psycopg.connect(url, autocommit=True) as conn:
            for table, n in load(conn).items():
                print(f"{table:18} {n:>3} rows")
            print("\nTickets per tag:")
            for name, n in conn.execute("""SELECT g.name, count(*) FROM tags g JOIN ticket_tags tt USING (tag_id)
                                           GROUP BY g.name ORDER BY count(*) DESC, g.name"""):
                print(f"  {name:10} {n}")


if __name__ == "__main__":
    main()
