"""create situations table

Revision ID: 001
Revises:
Create Date: 2026-07-05
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from pgvector.sqlalchemy import Vector

revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")
    op.create_table(
        "situations",
        sa.Column("id", sa.dialects.postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("date", sa.Date, nullable=False),
        sa.Column("title", sa.String(255)),
        sa.Column("situation", sa.Text, nullable=False),
        sa.Column("context", sa.Text),
        sa.Column("decision", sa.Text),
        sa.Column("outcome", sa.Text),
        sa.Column("category", sa.String(100)),
        sa.Column("tags", sa.ARRAY(sa.String)),
        sa.Column("embedding", Vector(1536)),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
    )
    op.execute(
        "CREATE INDEX ON situations USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100)"
    )


def downgrade() -> None:
    op.drop_table("situations")
