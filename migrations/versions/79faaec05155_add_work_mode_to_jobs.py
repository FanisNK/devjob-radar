"""Add work_mode to jobs

Revision ID: 79faaec05155
Revises: 19ca4f215cf0
Create Date: 2026-11-27 14:20:23.811721

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '79faaec05155'
down_revision: Union[str, Sequence[str], None] = '19ca4f215cf0'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    work_mode_enum = sa.Enum(
        "remote",
        "hybrid",
        "onsite",
        name="workmode",
    )

    work_mode_enum.create(op.get_bind(), checkfirst=True)

    op.add_column(
        "jobs",
        sa.Column(
            "work_mode",
            work_mode_enum,
            server_default="remote",
            nullable=False,
        ),
    )


def downgrade() -> None:
    op.drop_column("jobs", "work_mode")

    work_mode_enum = sa.Enum(
        "remote",
        "hybrid",
        "onsite",
        name="workmode",
    )

    work_mode_enum.drop(op.get_bind(), checkfirst=True)
