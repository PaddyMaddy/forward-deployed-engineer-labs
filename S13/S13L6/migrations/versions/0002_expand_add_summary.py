"""EXPAND: add the new nullable column `summary` and copy existing data. Old and new app versions both keep working.

Revision ID: 0002
Revises: 0001
"""
import sqlalchemy as sa
from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None
BATCH = 500


def upgrade() -> None:
    with op.batch_alter_table("tickets") as b:
        b.add_column(sa.Column("summary", sa.Text, nullable=True))          # nullable: v1 does not write it
    conn = op.get_bind()
    while True:                                                             # backfill in small batches (no long locks)
        moved = conn.execute(sa.text("UPDATE tickets SET summary = short_desc WHERE id IN "
                                     "(SELECT id FROM tickets WHERE summary IS NULL LIMIT :n)"), {"n": BATCH}).rowcount
        if not moved:
            break


def downgrade() -> None:
    with op.batch_alter_table("tickets") as b:
        b.drop_column("summary")
