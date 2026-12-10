"""External scanner result columns.

Adds scanner attribution to findings and engine execution metadata to scans
so AEGIS can store real scanner outputs instead of simulated scores.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "e8f9a0b1c2d3"
down_revision: str | None = "d4e9f2a8c6b1"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "findings",
        sa.Column("scanner", sa.String(length=64), nullable=True),
    )
    op.add_column(
        "scans",
        sa.Column("engines_used", sa.JSON(), nullable=True),
    )
    op.add_column(
        "scans",
        sa.Column("engine_errors", sa.JSON(), nullable=True),
    )
    op.add_column(
        "scans",
        sa.Column("scanner_outputs", sa.JSON(), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("scans", "scanner_outputs")
    op.drop_column("scans", "engine_errors")
    op.drop_column("scans", "engines_used")
    op.drop_column("findings", "scanner")
