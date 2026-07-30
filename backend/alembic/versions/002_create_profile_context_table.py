"""create profile_context table

Revision ID: 002
Revises: 001
Create Date: 2026-07-12
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "002"
down_revision: Union[str, None] = "001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "profile_context",
        sa.Column("key", sa.String(100), primary_key=True),
        sa.Column("content", sa.Text, nullable=False, server_default=""),
        sa.Column("updated_at", sa.DateTime, server_default=sa.func.now(), onupdate=sa.func.now()),
    )
    op.execute("INSERT INTO profile_context (key, content) VALUES ('main', '')")


def downgrade() -> None:
    op.drop_table("profile_context")
