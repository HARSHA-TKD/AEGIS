"""Widen external finding identifier columns.

Real scanner rule IDs and CWE descriptions exceed the original short columns.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "f7a3c1d9e4b2"
down_revision: str | None = "e8f9a0b1c2d3"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.alter_column("findings", "rule_id", existing_type=sa.String(length=64), type_=sa.Text(), existing_nullable=False)
    op.alter_column("findings", "cwe", existing_type=sa.String(length=32), type_=sa.Text(), existing_nullable=False)


def downgrade() -> None:
    op.alter_column("findings", "cwe", existing_type=sa.Text(), type_=sa.String(length=32), existing_nullable=False)
    op.alter_column("findings", "rule_id", existing_type=sa.Text(), type_=sa.String(length=64), existing_nullable=False)
