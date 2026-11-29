"""create observations

Revision ID: 0001_create_observations
"""

import sqlalchemy as sa
from alembic import op

revision = "0001_create_observations"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "observations",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("confirmed_at", sa.DateTime(), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("context", sa.JSON(), nullable=False),
        sa.Column("image_reference", sa.String(length=255), nullable=True),
        sa.Column("original_analysis", sa.JSON(), nullable=False),
        sa.Column("final_analysis", sa.JSON(), nullable=False),
        sa.Column("provider", sa.String(length=64), nullable=False),
        sa.Column("prompt_version", sa.String(length=128), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("observations")
