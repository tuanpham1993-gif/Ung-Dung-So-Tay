"""Bảng: billing_periods (đợt 2); invoices, invoice_lines (đợt 3, Lợi). Căn cứ SRS mục 5, BR-11."""

from sqlalchemy import BigInteger, CheckConstraint, ForeignKey, Index, SmallInteger, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin


class BillingPeriod(TimestampMixin, Base):
    __tablename__ = "billing_periods"
    __table_args__ = (
        UniqueConstraint("household_id", "year", "month", name="uq_billing_periods_household_year_month"),
        CheckConstraint("month BETWEEN 1 AND 12", name="ck_billing_periods_month"),
        CheckConstraint("status IN ('open', 'closed')", name="ck_billing_periods_status"),
        Index("ix_billing_periods_household_id", "household_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    household_id: Mapped[int] = mapped_column(ForeignKey("households.id"))
    year: Mapped[int] = mapped_column(SmallInteger)
    month: Mapped[int] = mapped_column(SmallInteger)
    status: Mapped[str] = mapped_column(String(20), server_default="open")
