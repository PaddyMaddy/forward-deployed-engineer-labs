"""add tickets.sla_due_at (expand, backfill, then enforce NOT NULL)

Revision ID: 0002
Revises: 0001
Create Date: 2026-11-30 10:30:00

A safe schema change on a live table, in three steps inside one migration:
1. expand: add the column as NULLable (instant, no table rewrite in PostgreSQL)
2. backfill: compute it for existing rows from priority and opened_at
3. contract: make it NOT NULL once every row has a value
On very large tables, run step 2 in batches in a separate job and step 3 in a later release.
"""
from collections.abc import Sequence
from datetime import timedelta

import sqlalchemy as sa
from alembic import op

revision: str = "0002"
down_revision: str | Sequence[str] | None = "0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

SLA_HOURS = {"P1": 4, "P2": 8, "P3": 72, "P4": 120}


def upgrade() -> None:
    with op.batch_alter_table("tickets") as batch:
        batch.add_column(sa.Column("sla_due_at", sa.DateTime(timezone=True), nullable=True))

    if op.get_context().dialect.name == "postgresql":            # one set-based UPDATE (also works with --sql)
        op.execute("""UPDATE tickets SET sla_due_at = opened_at + CASE priority
                          WHEN 'P1' THEN interval '4 hours'  WHEN 'P2' THEN interval '8 hours'
                          WHEN 'P3' THEN interval '72 hours' ELSE interval '120 hours' END""")
    else:                                                          # SQLite: compute the value in Python
        tickets = sa.table("tickets", sa.column("id", sa.Integer), sa.column("priority", sa.String),
                           sa.column("opened_at", sa.DateTime(timezone=True)),
                           sa.column("sla_due_at", sa.DateTime(timezone=True)))
        conn = op.get_bind()
        for tid, prio, opened in conn.execute(sa.select(tickets.c.id, tickets.c.priority, tickets.c.opened_at)).all():
            conn.execute(tickets.update().where(tickets.c.id == tid).values(sla_due_at=opened + timedelta(hours=SLA_HOURS[prio])))

    with op.batch_alter_table("tickets") as batch:
        batch.alter_column("sla_due_at", existing_type=sa.DateTime(timezone=True), nullable=False)


def downgrade() -> None:
    with op.batch_alter_table("tickets") as batch:
        batch.drop_column("sla_due_at")
