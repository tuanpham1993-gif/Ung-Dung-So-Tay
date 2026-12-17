"""Bảng: payments (lần thu tiền của một hóa đơn). Căn cứ SRS mục 5, FR-ROOM-06, NFR-07.

Mỗi lần thu một dòng; không xóa: ghi nhầm thì hủy (voided_at + lý do) và tính lại hóa đơn.
Số tiền cùng dấu với tổng hóa đơn: hóa đơn âm (trả lại tiền thu trước) thì lần "thu" là số âm = chủ nhà trả lại.
bank_transactions (webhook ngân hàng, FR-ROOM-07) làm sau.
"""

from datetime import date, datetime

from sqlalchemy import BigInteger, CheckConstraint, Date, DateTime, ForeignKey, Index, String, Text, text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin

PAYMENT_METHODS = ("cash", "transfer", "bank")  # bank: tự khớp qua webhook (để sau)


class Payment(TimestampMixin, Base):
    __tablename__ = "payments"
    __table_args__ = (
        CheckConstraint("amount <> 0", name="ck_payments_amount"),
        CheckConstraint(f"method IN {PAYMENT_METHODS!r}", name="ck_payments_method"),
        CheckConstraint(
            "(voided_at IS NULL) = (void_reason IS NULL) AND (voided_at IS NULL) = (voided_by IS NULL)",
            name="ck_payments_void",
        ),
        Index("ix_payments_household_id", "household_id"),
        Index("ix_payments_invoice_id", "invoice_id"),
        Index(
            "uq_payments_household_idempotency",
            "household_id",
            "idempotency_key",
            unique=True,
            postgresql_where=text("idempotency_key IS NOT NULL"),
        ),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    household_id: Mapped[int] = mapped_column(ForeignKey("households.id"))
    invoice_id: Mapped[int] = mapped_column(ForeignKey("invoices.id"))
    amount: Mapped[int] = mapped_column(BigInteger)
    method: Mapped[str] = mapped_column(String(20))
    paid_on: Mapped[date] = mapped_column(Date)
    received_by: Mapped[int] = mapped_column(ForeignKey("users.id"))
    note: Mapped[str | None] = mapped_column(Text)
    idempotency_key: Mapped[str | None] = mapped_column(String(64))
    voided_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    voided_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    void_reason: Mapped[str | None] = mapped_column(Text)
