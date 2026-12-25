"""Show row-level security doing its job against a real PostgreSQL database.

    DATABASE_URL=postgresql://pm_app:change-me-locally@localhost:5432/helpdesk \
    SVC_DATABASE_URL=postgresql://pm_svc_reporting:change-me-locally-too@localhost:5432/helpdesk python rls_demo.py
"""
from __future__ import annotations

import os

import psycopg

from app.repo import PgRepo


def show(title: str, rows: list[dict]) -> None:
    print(f"{title}: {len(rows)} rows")
    for r in rows:
        print(f"   #{r['id']} {r['tenant_id']:<12} {r['sensitivity']:<12} {r['title']}")


def main() -> None:
    app = PgRepo(os.environ["DATABASE_URL"])
    show("1. paddymaddy, viewer", app.list_tickets("paddymaddy", "viewer"))
    show("2. paddymaddy, agent", app.list_tickets("paddymaddy", "agent"))
    show("3. acme-sample, agent", app.list_tickets("acme-sample", "agent"))
    show("4. tenant NOT set (bug in the app)", app.list_tickets(None, "admin"))
    try:
        app.create_ticket("paddymaddy", "admin", "Sneaky row", "paddy", row_tenant="acme-sample")
    except psycopg.errors.InsufficientPrivilege as e:
        print("5. insert into another tenant:", str(e).splitlines()[0])
    print("6. paddymaddy closes acme ticket #4 ->", app.close_ticket("paddymaddy", "agent", 4), "rows updated")
    svc = PgRepo(os.environ["SVC_DATABASE_URL"])
    show("7. service account svc_reporting (all tenants, no confidential)", svc.list_tickets(None, None))
    try:
        with psycopg.connect(os.environ["SVC_DATABASE_URL"]) as c:
            c.execute("UPDATE helpdesk.tickets SET status = 'closed'")
    except psycopg.errors.InsufficientPrivilege as e:
        print("8. service account tries to update:", str(e).splitlines()[0])


if __name__ == "__main__":
    main()
