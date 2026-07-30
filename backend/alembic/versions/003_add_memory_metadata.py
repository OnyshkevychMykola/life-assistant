"""add memory metadata fields to situations

Revision ID: 003
Revises: 002
Create Date: 2026-07-30
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "003"
down_revision: Union[str, None] = "002"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("situations", sa.Column("importance", sa.Float, nullable=False, server_default="0.5"))
    op.add_column("situations", sa.Column("confidence", sa.Float, nullable=False, server_default="0.8"))
    op.add_column("situations", sa.Column("status", sa.String(20), nullable=False, server_default="active"))
    op.add_column("situations", sa.Column("memory_type", sa.String(50), nullable=False, server_default="episode"))
    op.add_column("situations", sa.Column("valid_to", sa.Date, nullable=True))


def downgrade() -> None:
    op.drop_column("situations", "valid_to")
    op.drop_column("situations", "memory_type")
    op.drop_column("situations", "status")
    op.drop_column("situations", "confidence")
    op.drop_column("situations", "importance")
