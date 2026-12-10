"""intel news feed

Revision ID: a1b2c3d4e5f6
Revises: f7a3c1d9e4b2
Create Date: 2026-04-09
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "a1b2c3d4e5f6"
down_revision: str | None = "f7a3c1d9e4b2"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "intel_news",
        sa.Column("id", sa.String(length=32), nullable=False),
        sa.Column("guid", sa.String(length=512), nullable=False),
        sa.Column("source", sa.String(length=120), nullable=False),
        sa.Column("title", sa.String(length=500), nullable=False),
        sa.Column("url", sa.Text(), nullable=False),
        sa.Column("summary", sa.Text(), nullable=False),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("fetched_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("tags", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_intel_news")),
        sa.UniqueConstraint("guid", name=op.f("uq_intel_news_guid")),
    )
    op.create_index(op.f("ix_intel_news_fetched_at"), "intel_news", ["fetched_at"], unique=False)
    op.create_index(op.f("ix_intel_news_guid"), "intel_news", ["guid"], unique=True)
    op.create_index(op.f("ix_intel_news_published_at"), "intel_news", ["published_at"], unique=False)
    op.create_index(op.f("ix_intel_news_source"), "intel_news", ["source"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_intel_news_source"), table_name="intel_news")
    op.drop_index(op.f("ix_intel_news_published_at"), table_name="intel_news")
    op.drop_index(op.f("ix_intel_news_guid"), table_name="intel_news")
    op.drop_index(op.f("ix_intel_news_fetched_at"), table_name="intel_news")
    op.drop_table("intel_news")
