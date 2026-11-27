"""Add employment type to jobs

Revision ID: 43ed44774e37
Revises: 79faaec05155
Create Date: 2026-11-27 15:05:26.901657

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '43ed44774e37'
down_revision: Union[str, Sequence[str], None] = '79faaec05155'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    employment_type_enum = sa.Enum(
        "full_time",
        "part_time",
        "contract",
        "internship",
        "freelance",
        name="employmenttype",
    )

    employment_type_enum.create(op.get_bind(), checkfirst=True)

    op.add_column(
        "jobs",
        sa.Column(
            "employment_type",
            employment_type_enum,
            server_default="full_time",
            nullable=False,
        ),
    )


def downgrade() -> None:
    op.drop_column("jobs", "employment_type")

    employment_type_enum = sa.Enum(
        "full_time",
        "part_time",
        "contract",
        "internship",
        "freelance",
        name="employmenttype",
    )

    employment_type_enum.drop(op.get_bind(), checkfirst=True)