"""v1: tickets table (the app stores a short description)

Revision ID: 0001
"""
import sqlalchemy as sa
from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table("tickets",
                    sa.Column("id", sa.Integer, primary_key=True),
                    sa.Column("number", sa.String(16), nullable=False, unique=True),
                    sa.Column("short_desc", sa.String(200), nullable=False))


def downgrade() -> None:
    op.drop_table("tickets")
