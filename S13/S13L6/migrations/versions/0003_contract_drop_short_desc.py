"""CONTRACT: drop the legacy column. Run only after every running app version is v3 (v1 would break).

Revision ID: 0003
Revises: 0002
"""
import sqlalchemy as sa
from alembic import op

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    conn = op.get_bind()
    conn.execute(sa.text("UPDATE tickets SET summary = short_desc WHERE summary IS NULL"))   # last stragglers from v1 writes
    with op.batch_alter_table("tickets") as b:
        b.alter_column("summary", existing_type=sa.Text, nullable=False)
        b.drop_column("short_desc")


def downgrade() -> None:
    with op.batch_alter_table("tickets") as b:
        b.add_column(sa.Column("short_desc", sa.String(200), nullable=True))
    op.get_bind().execute(sa.text("UPDATE tickets SET short_desc = substr(summary, 1, 200)"))
