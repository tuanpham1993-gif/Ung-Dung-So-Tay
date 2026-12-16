"""lam tron tung dong 1.000d (F07, BR-18)

Revision ID: 0006
Revises: 0005
Create Date: 2026-12-16 21:10:00
"""

from alembic import op

revision = "0006"
down_revision = "0005"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.drop_constraint("ck_households_rounding", "households", type_="check")
    op.create_check_constraint(
        "ck_households_rounding", "households", "rounding IN ('none', 'thousand', 'line_thousand')"
    )


def downgrade() -> None:
    op.execute("UPDATE households SET rounding = 'thousand' WHERE rounding = 'line_thousand'")
    op.drop_constraint("ck_households_rounding", "households", type_="check")
    op.create_check_constraint("ck_households_rounding", "households", "rounding IN ('none', 'thousand')")
