"""Nền: households, users, memberships, audit_logs

Revision ID: 0001
Revises:
Create Date: 2026-12-14
"""
import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def _timestamps() -> list[sa.Column]:
    return [
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    ]


def upgrade() -> None:
    op.create_table(
        "households",
        sa.Column("id", sa.BigInteger(), primary_key=True),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("closing_day", sa.SmallInteger()),
        sa.Column("due_day", sa.SmallInteger()),
        sa.Column("reminder_day", sa.SmallInteger()),
        sa.Column("utility_bill_reminder_day", sa.SmallInteger()),
        sa.Column("collect_mode", sa.String(20), server_default="postpaid", nullable=False),
        sa.Column("rounding", sa.String(20), server_default="none", nullable=False),
        sa.Column("refund_notice_days", sa.SmallInteger()),
        sa.Column("refund_min_stay_months", sa.SmallInteger()),
        sa.Column("utility_variance_mode", sa.String(20), server_default="owner_bears", nullable=False),
        sa.Column("bank_code", sa.String(20)),
        sa.Column("bank_account_no", sa.String(30)),
        sa.Column("bank_account_name", sa.String(200)),
        *_timestamps(),
        sa.CheckConstraint("closing_day BETWEEN 1 AND 31", name="ck_households_closing_day"),
        sa.CheckConstraint("due_day BETWEEN 1 AND 31", name="ck_households_due_day"),
        sa.CheckConstraint("reminder_day BETWEEN 1 AND 31", name="ck_households_reminder_day"),
        sa.CheckConstraint(
            "utility_bill_reminder_day BETWEEN 1 AND 31", name="ck_households_utility_reminder_day"
        ),
        sa.CheckConstraint("collect_mode IN ('prepaid', 'postpaid')", name="ck_households_collect_mode"),
        sa.CheckConstraint("rounding IN ('none', 'thousand')", name="ck_households_rounding"),
        sa.CheckConstraint(
            "utility_variance_mode IN ('owner_bears', 'split_by_usage')", name="ck_households_variance_mode"
        ),
        sa.CheckConstraint("refund_notice_days >= 0", name="ck_households_refund_notice_days"),
        sa.CheckConstraint("refund_min_stay_months >= 0", name="ck_households_refund_min_stay"),
    )

    op.create_table(
        "users",
        sa.Column("id", sa.BigInteger(), primary_key=True),
        sa.Column("username", sa.String(100), unique=True),
        sa.Column("phone", sa.String(20), unique=True),
        sa.Column("email", sa.String(255), unique=True),
        sa.Column("display_name", sa.String(200), nullable=False),
        sa.Column("password_hash", sa.String(255), nullable=False),
        sa.Column("status", sa.String(20), server_default="active", nullable=False),
        sa.Column("is_system_admin", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        sa.Column("must_change_password", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        sa.Column("failed_login_count", sa.SmallInteger(), server_default="0", nullable=False),
        sa.Column("locked_until", sa.DateTime(timezone=True)),
        sa.Column("token_version", sa.Integer(), server_default="0", nullable=False),
        *_timestamps(),
        sa.CheckConstraint("status IN ('active', 'locked')", name="ck_users_status"),
        sa.CheckConstraint(
            "username IS NOT NULL OR phone IS NOT NULL OR email IS NOT NULL", name="ck_users_login_id"
        ),
        sa.CheckConstraint("failed_login_count >= 0", name="ck_users_failed_login_count"),
    )

    op.create_table(
        "memberships",
        sa.Column("id", sa.BigInteger(), primary_key=True),
        sa.Column("user_id", sa.BigInteger(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("household_id", sa.BigInteger(), sa.ForeignKey("households.id"), nullable=False),
        sa.Column("role", sa.String(20), nullable=False),
        sa.Column("can_edit", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        *_timestamps(),
        sa.UniqueConstraint("user_id", "household_id", name="uq_memberships_user_household"),
        sa.CheckConstraint("role IN ('owner', 'family')", name="ck_memberships_role"),
    )
    op.create_index("ix_memberships_household_id", "memberships", ["household_id"])

    op.create_table(
        "audit_logs",
        sa.Column("id", sa.BigInteger(), primary_key=True),
        sa.Column("household_id", sa.BigInteger(), sa.ForeignKey("households.id")),
        sa.Column("user_id", sa.BigInteger(), sa.ForeignKey("users.id")),
        sa.Column("action", sa.String(50), nullable=False),
        sa.Column("table_name", sa.String(100), nullable=False),
        sa.Column("record_id", sa.BigInteger()),
        sa.Column("before_value", postgresql.JSONB()),
        sa.Column("after_value", postgresql.JSONB()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_audit_logs_household_id", "audit_logs", ["household_id"])
    op.create_index("ix_audit_logs_table_record", "audit_logs", ["table_name", "record_id"])


def downgrade() -> None:
    op.drop_table("audit_logs")
    op.drop_table("memberships")
    op.drop_table("users")
    op.drop_table("households")
