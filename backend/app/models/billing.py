"""Bảng: billing_periods, invoices, invoice_lines. Căn cứ SRS mục 5, BR-03, BR-04, BR-11, BR-18.

Kỳ (year, month) là tháng lịch (BR-11): tiền phòng và phí cố định tính theo tháng; chỉ số điện nước thuộc
tháng chứa ngày ghi số.
"""

from datetime import date, datetime

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    SmallInteger,
    String,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin


class BillingPeriod(TimestampMixin, Base):
    __tablename__ = "billing_periods"
    __table_args__ = (
        UniqueConstraint("household_id", "year", "month", name="uq_billing_periods_household_year_month"),
        CheckConstraint("month BETWEEN 1 AND 12", name="ck_billing_periods_month"),
        CheckConstraint("status IN ('open', 'closed')", name="ck_billing_periods_status"),
        CheckConstraint("end_date >= start_date", name="ck_billing_periods_dates"),
        Index("ix_billing_periods_household_id", "household_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    household_id: Mapped[int] = mapped_column(ForeignKey("households.id"))
    year: Mapped[int] = mapped_column(SmallInteger)
    month: Mapped[int] = mapped_column(SmallInteger)
    status: Mapped[str] = mapped_column(String(20), server_default="open")
    start_date: Mapped[date] = mapped_column(Date)
    end_date: Mapped[date] = mapped_column(Date)  # ngày cuối của kỳ (tính cả ngày này)


INVOICE_KINDS = ("monthly", "move_in", "final", "adjustment")
INVOICE_STATUSES = (
    "draft",
    "sent",
    "partially_paid",
    "paid",
    "cancelled",
)  # "Quá hạn" tính từ due_date, không lưu (BR-04)


class Invoice(TimestampMixin, Base):
    """Hóa đơn của một phòng. Tổng có thể âm (hóa đơn cuối kỳ trả lại tiền phòng thu trước, bản điều chỉnh giảm).

    monthly: hóa đơn tháng; move_in: thu khi vào ở; final: cuối kỳ khi trả phòng;
    adjustment: bản điều chỉnh của hóa đơn đã gửi (BR-03), trỏ về hóa đơn gốc.
    """

    __tablename__ = "invoices"
    __table_args__ = (
        CheckConstraint(f"kind IN {INVOICE_KINDS!r}", name="ck_invoices_kind"),
        CheckConstraint(f"status IN {INVOICE_STATUSES!r}", name="ck_invoices_status"),
        CheckConstraint("(kind = 'adjustment') = (adjusts_invoice_id IS NOT NULL)", name="ck_invoices_adjustment"),
        # Đã trả cùng dấu và không vượt tổng (hóa đơn âm: số đã trả lại là số âm), F08.
        CheckConstraint(
            "(total >= 0 AND paid_amount >= 0 AND paid_amount <= total)"
            " OR (total < 0 AND paid_amount <= 0 AND paid_amount >= total)",
            name="ck_invoices_paid_amount",
        ),
        CheckConstraint("total = subtotal + rounding_adjustment", name="ck_invoices_total"),
        CheckConstraint("status IN ('draft', 'cancelled') OR sent_at IS NOT NULL", name="ck_invoices_sent_at"),
        Index("ix_invoices_household_period_status", "household_id", "period_id", "status"),
        Index("ix_invoices_tenancy_id", "tenancy_id"),
        Index(
            "uq_invoices_tenancy_period_monthly",
            "tenancy_id",
            "period_id",
            unique=True,
            postgresql_where=text("kind = 'monthly' AND status <> 'cancelled'"),
        ),
        Index(
            "uq_invoices_tenancy_move_in",
            "tenancy_id",
            unique=True,
            postgresql_where=text("kind = 'move_in' AND status <> 'cancelled'"),
        ),
        Index(
            "uq_invoices_tenancy_final",
            "tenancy_id",
            unique=True,
            postgresql_where=text("kind = 'final' AND status <> 'cancelled'"),
        ),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    household_id: Mapped[int] = mapped_column(ForeignKey("households.id"))
    period_id: Mapped[int] = mapped_column(ForeignKey("billing_periods.id"))
    room_id: Mapped[int] = mapped_column(ForeignKey("rooms.id"))
    tenancy_id: Mapped[int] = mapped_column(ForeignKey("tenancies.id"))
    kind: Mapped[str] = mapped_column(String(20))
    adjusts_invoice_id: Mapped[int | None] = mapped_column(ForeignKey("invoices.id"))
    status: Mapped[str] = mapped_column(String(20), server_default="draft")
    subtotal: Mapped[int] = mapped_column(BigInteger)  # tổng các dòng, mỗi dòng đã làm tròn về đồng
    rounding_adjustment: Mapped[int] = mapped_column(BigInteger, server_default="0")  # BR-18: làm tròn tổng
    total: Mapped[int] = mapped_column(BigInteger)
    paid_amount: Mapped[int] = mapped_column(BigInteger, server_default="0")
    due_date: Mapped[date | None] = mapped_column(Date)
    transfer_code: Mapped[str | None] = mapped_column(String(40), unique=True)  # nội dung chuyển khoản (F08)
    sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    note: Mapped[str | None] = mapped_column(Text)
    public_token: Mapped[str | None] = mapped_column(String(43), unique=True)  # xem không cần đăng nhập (BR-30)
    meter_deferred: Mapped[bool] = mapped_column(Boolean, server_default=text("false"))  # gửi trước, chưa có điện nước
    # Lý do chưa gửi được (thiếu chỉ số, thiếu hóa đơn điện lực, chưa có giá...). Rỗng mới được gửi (BR-14).
    warnings: Mapped[list | None] = mapped_column(JSONB)


class InvoiceLine(TimestampMixin, Base):
    """Ảnh chụp một dòng phí lúc lập hóa đơn; không tính lại từ bảng phí (BR-17, BR-19).

    amount = quantity × unit_price (× days ÷ period_days nếu tính theo ngày), làm tròn về đồng (BR-18).
    meta lưu chỉ số cũ/mới, đồng hồ, khoảng ngày tính tiền phòng.
    """

    __tablename__ = "invoice_lines"
    __table_args__ = (
        CheckConstraint("quantity >= 0", name="ck_invoice_lines_quantity"),
        CheckConstraint(
            "(days IS NULL) = (period_days IS NULL) AND (period_days IS NULL OR (period_days > 0 AND days >= 0))",
            name="ck_invoice_lines_days",
        ),
        Index("ix_invoice_lines_household_id", "household_id"),
        Index("ix_invoice_lines_invoice_id", "invoice_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    household_id: Mapped[int] = mapped_column(ForeignKey("households.id"))
    invoice_id: Mapped[int] = mapped_column(ForeignKey("invoices.id"))
    fee_template_id: Mapped[int | None] = mapped_column(ForeignKey("fee_templates.id"))
    label: Mapped[str] = mapped_column(String(200))
    quantity: Mapped[int] = mapped_column(BigInteger, server_default="1")
    unit_price: Mapped[int] = mapped_column(BigInteger)  # có thể âm: dòng trả lại, dòng điều chỉnh
    days: Mapped[int | None] = mapped_column(Integer)
    period_days: Mapped[int | None] = mapped_column(Integer)
    amount: Mapped[int] = mapped_column(BigInteger)
    meta: Mapped[dict | None] = mapped_column(JSONB)
    sort_order: Mapped[int] = mapped_column(Integer, server_default="0")
