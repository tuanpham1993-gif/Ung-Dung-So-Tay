"""ban 1.1 hoa don: thang lich, han dong theo so ngay, huy nhap, gui truoc tien phong (BR-11, BR-18, BR-27)

Revision ID: 0010
Revises: 0009
Create Date: 2026-12-17
"""

import sqlalchemy as sa
from alembic import op

revision = "0010"
down_revision = "0009"
branch_labels = None
depends_on = None

# Ngày đầu và ngày cuối của tháng (year, month).
FIRST_DAY = "make_date({y}, {m}, 1)"
LAST_DAY = "(make_date({y}, {m}, 1) + interval '1 month' - interval '1 day')::date"


def _check(table: str, name: str, condition: str) -> None:
    op.drop_constraint(name, table, type_="check")
    op.create_check_constraint(name, table, condition)


# Chỉ số của kỳ đã gửi hóa đơn giữ nguyên tháng (đã thu tiền, chuyển sang tháng sau sẽ bị thu lại);
# chỉ số chưa thu chuyển sang tháng chứa ngày ghi số.
READING_MONTHS = """
    SELECT r.id, r.household_id, r.meter_id,
        CASE WHEN billed THEN p.year ELSE EXTRACT(YEAR FROM r.read_on)::int END AS year,
        CASE WHEN billed THEN p.month ELSE EXTRACT(MONTH FROM r.read_on)::int END AS month
    FROM meter_readings r
    JOIN billing_periods p ON p.id = r.period_id
    CROSS JOIN LATERAL (
        SELECT EXISTS (
            SELECT 1 FROM invoices i
            WHERE i.period_id = r.period_id AND i.kind = 'monthly' AND i.status <> 'draft'
        ) AS billed
    ) AS sent
    WHERE r.kind = 'period_end'
"""


def _monthly_reading_periods() -> None:
    """Gán lại tháng cho chỉ số chốt; hai lần chốt rơi vào cùng một tháng thì dừng và báo rõ."""
    duplicated = (
        op.get_bind()
        .execute(
            sa.text(
                f"SELECT m.name, t.month || '/' || t.year FROM ({READING_MONTHS}) t JOIN meters m ON m.id = t.meter_id"
                " GROUP BY m.id, m.name, t.year, t.month HAVING count(*) > 1"
            )
        )
        .fetchall()
    )
    if duplicated:
        detail = ", ".join(f"{name} ({month})" for name, month in duplicated)
        raise RuntimeError(f"Có hai lần chốt số trong cùng một tháng, cần xử lý trước khi nâng cấp: {detail}")

    op.execute(
        "INSERT INTO billing_periods (household_id, year, month, start_date, end_date)"
        f" SELECT DISTINCT t.household_id, t.year, t.month,"
        f" {FIRST_DAY.format(y='t.year', m='t.month')}, {LAST_DAY.format(y='t.year', m='t.month')}"
        f" FROM ({READING_MONTHS}) t"
        " ON CONFLICT (household_id, year, month) DO NOTHING"
    )
    op.drop_index("uq_meter_readings_meter_period", table_name="meter_readings")
    op.execute(
        f"UPDATE meter_readings r SET period_id = p.id FROM ({READING_MONTHS}) t, billing_periods p"
        " WHERE r.id = t.id AND p.household_id = t.household_id AND p.year = t.year AND p.month = t.month"
    )
    op.create_index(
        "uq_meter_readings_meter_period",
        "meter_readings",
        ["meter_id", "period_id"],
        unique=True,
        postgresql_where=sa.text("kind = 'period_end'"),
    )


def _invoice_indexes(monthly_name: str, monthly_column: str, suffix: str) -> None:
    op.create_index(
        monthly_name,
        "invoices",
        [monthly_column, "period_id"],
        unique=True,
        postgresql_where=sa.text("kind = 'monthly'" + suffix),
    )
    for kind in ("move_in", "final"):
        op.create_index(
            f"uq_invoices_tenancy_{kind}",
            "invoices",
            ["tenancy_id"],
            unique=True,
            postgresql_where=sa.text(f"kind = '{kind}'" + suffix),
        )


def upgrade() -> None:
    op.add_column("households", sa.Column("due_days", sa.SmallInteger()))
    op.create_check_constraint("ck_households_due_days", "households", "due_days BETWEEN 0 AND 60")
    op.add_column(
        "households",
        sa.Column("prepaid_refund_mode", sa.String(20), server_default="refund_by_days", nullable=False),
    )
    op.create_check_constraint(
        "ck_households_prepaid_refund_mode", "households", "prepaid_refund_mode IN ('refund_by_days', 'no_refund')"
    )
    op.drop_constraint("ck_households_due_day", "households", type_="check")
    op.drop_constraint("ck_households_collect_mode", "households", type_="check")
    op.drop_column("households", "due_day")
    op.drop_column("households", "collect_mode")
    op.drop_constraint("ck_households_rounding", "households", type_="check")
    op.execute("UPDATE households SET rounding = 'total' WHERE rounding = 'thousand'")
    op.execute("UPDATE households SET rounding = 'line' WHERE rounding = 'line_thousand'")
    op.create_check_constraint("ck_households_rounding", "households", "rounding IN ('none', 'total', 'line')")

    op.execute(
        f"UPDATE billing_periods SET start_date = {FIRST_DAY.format(y='year', m='month')},"
        f" end_date = {LAST_DAY.format(y='year', m='month')}"
    )
    _monthly_reading_periods()

    _check("meter_readings", "ck_meter_readings_kind", "kind IN ('period_end', 'move_out', 'move_in')")
    _check(
        "meter_readings",
        "ck_meter_readings_move_out_tenancy",
        "(kind IN ('move_out', 'move_in')) = (tenancy_id IS NOT NULL)",
    )
    op.create_index(
        "uq_meter_readings_meter_move_in",
        "meter_readings",
        ["meter_id", "tenancy_id"],
        unique=True,
        postgresql_where=sa.text("kind = 'move_in'"),
    )
    op.add_column("meter_readings", sa.Column("skipped_by_invoice_id", sa.BigInteger()))
    op.create_foreign_key(
        "fk_meter_readings_skipped_by_invoice_id_invoices",
        "meter_readings",
        "invoices",
        ["skipped_by_invoice_id"],
        ["id"],
    )

    _check("invoices", "ck_invoices_status", "status IN ('draft', 'sent', 'partially_paid', 'paid', 'cancelled')")
    _check("invoices", "ck_invoices_sent_at", "status IN ('draft', 'cancelled') OR sent_at IS NOT NULL")
    op.add_column("invoices", sa.Column("public_token", sa.String(43)))
    op.create_unique_constraint("uq_invoices_public_token", "invoices", ["public_token"])
    op.add_column(
        "invoices", sa.Column("meter_deferred", sa.Boolean(), server_default=sa.text("false"), nullable=False)
    )
    for name in ("uq_invoices_room_period_monthly", "uq_invoices_tenancy_move_in", "uq_invoices_tenancy_final"):
        op.drop_index(name, table_name="invoices")
    _invoice_indexes("uq_invoices_tenancy_period_monthly", "tenancy_id", " AND status <> 'cancelled'")


def downgrade() -> None:
    # Bản cũ không có hóa đơn đã hủy và chỉ số lúc vào ở.
    op.drop_constraint("fk_meter_readings_skipped_by_invoice_id_invoices", "meter_readings", type_="foreignkey")
    op.drop_column("meter_readings", "skipped_by_invoice_id")
    op.execute("DELETE FROM invoice_lines WHERE invoice_id IN (SELECT id FROM invoices WHERE status = 'cancelled')")
    op.execute("DELETE FROM invoices WHERE status = 'cancelled'")

    for name in ("uq_invoices_tenancy_period_monthly", "uq_invoices_tenancy_move_in", "uq_invoices_tenancy_final"):
        op.drop_index(name, table_name="invoices")
    _invoice_indexes("uq_invoices_room_period_monthly", "room_id", "")
    op.drop_column("invoices", "meter_deferred")
    op.drop_constraint("uq_invoices_public_token", "invoices", type_="unique")
    op.drop_column("invoices", "public_token")
    _check("invoices", "ck_invoices_sent_at", "status = 'draft' OR sent_at IS NOT NULL")
    _check("invoices", "ck_invoices_status", "status IN ('draft', 'sent', 'partially_paid', 'paid')")

    op.drop_index("uq_meter_readings_meter_move_in", table_name="meter_readings")
    op.execute("DELETE FROM meter_readings WHERE kind = 'move_in'")
    _check("meter_readings", "ck_meter_readings_move_out_tenancy", "(kind = 'move_out') = (tenancy_id IS NOT NULL)")
    _check("meter_readings", "ck_meter_readings_kind", "kind IN ('period_end', 'move_out')")

    op.drop_constraint("ck_households_rounding", "households", type_="check")
    op.execute("UPDATE households SET rounding = 'thousand' WHERE rounding = 'total'")
    op.execute("UPDATE households SET rounding = 'line_thousand' WHERE rounding = 'line'")
    op.create_check_constraint(
        "ck_households_rounding", "households", "rounding IN ('none', 'thousand', 'line_thousand')"
    )
    op.add_column("households", sa.Column("collect_mode", sa.String(20), server_default="postpaid", nullable=False))
    op.create_check_constraint("ck_households_collect_mode", "households", "collect_mode IN ('prepaid', 'postpaid')")
    op.add_column("households", sa.Column("due_day", sa.SmallInteger()))
    op.create_check_constraint("ck_households_due_day", "households", "due_day BETWEEN 1 AND 31")
    op.drop_constraint("ck_households_prepaid_refund_mode", "households", type_="check")
    op.drop_column("households", "prepaid_refund_mode")
    op.drop_constraint("ck_households_due_days", "households", type_="check")
    op.drop_column("households", "due_days")
