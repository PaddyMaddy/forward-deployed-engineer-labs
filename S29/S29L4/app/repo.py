"""Data access with PostgreSQL row-level security: every request runs in a transaction that first sets the tenant
and the user's role, so the database itself filters rows. The app never builds "WHERE tenant_id = ..." by hand."""
from __future__ import annotations

from contextlib import contextmanager

import psycopg
from psycopg.rows import dict_row


class PgRepo:
    def __init__(self, dsn: str):
        self.dsn = dsn

    @contextmanager
    def session(self, tenant: str | None, role: str | None):
        with psycopg.connect(self.dsn, row_factory=dict_row) as conn:
            with conn.transaction():
                if tenant is not None:
                    conn.execute("SELECT set_config('app.tenant_id', %s, true)", (tenant,))   # true = this transaction only
                if role is not None:
                    conn.execute("SELECT set_config('app.user_role', %s, true)", (role,))
                yield conn

    def list_tickets(self, tenant: str | None, role: str | None) -> list[dict]:
        with self.session(tenant, role) as c:
            return c.execute("SELECT id, tenant_id, title, sensitivity, status FROM helpdesk.tickets ORDER BY id").fetchall()

    def create_ticket(self, tenant: str, role: str, title: str, owner: str, row_tenant: str | None = None) -> dict:
        with self.session(tenant, role) as c:
            return c.execute("INSERT INTO helpdesk.tickets (tenant_id, title, owner) VALUES (%s, %s, %s) RETURNING id, tenant_id",
                             (row_tenant or tenant, title, owner)).fetchone()

    def close_ticket(self, tenant: str, role: str, ticket_id: int) -> int:
        with self.session(tenant, role) as c:
            return c.execute("UPDATE helpdesk.tickets SET status = 'closed' WHERE id = %s", (ticket_id,)).rowcount
