"""doi ngay chot cho chu nha xac nhan (BR-27)

Revision ID: 0011
Revises: 0010
Create Date: 2026-12-21
"""

import sqlalchemy as sa
from alembic import op

revision = "0011"
down_revision = "0010"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("households", sa.Column("pending_closing_day", sa.SmallInteger(), nullable=True))
    op.add_column("households", sa.Column("pending_closing_from", sa.Date(), nullable=True))
    op.create_check_constraint(
        "ck_households_pending_closing_day", "households", "pending_closing_day BETWEEN 1 AND 31"
    )
    # Hai cột đi cùng nhau: có ngày chờ thì phải có kỳ áp dụng.
    op.create_check_constraint(
        "ck_households_pending_closing_pair",
        "households",
        "(pending_closing_day IS NULL) = (pending_closing_from IS NULL)",
    )


def downgrade() -> None:
    op.drop_constraint("ck_households_pending_closing_pair", "households", type_="check")
    op.drop_constraint("ck_households_pending_closing_day", "households", type_="check")
    op.drop_column("households", "pending_closing_from")
    op.drop_column("households", "pending_closing_day")
