"""Bảng: audit_logs (Tuấn), notifications (Lợi thêm sau). Căn cứ SRS mục 5, NFR-07."""

from datetime import datetime

from sqlalchemy import BigInteger, DateTime, ForeignKey, Index, String, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin  # noqa: F401


class AuditLog(Base):
    """Ghi vết hóa đơn, thanh toán, phân quyền, hoàn cọc, du di. Chỉ thêm, không sửa, không xóa."""

    __tablename__ = "audit_logs"
    __table_args__ = (
        Index("ix_audit_logs_household_id", "household_id"),
        Index("ix_audit_logs_table_record", "table_name", "record_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    household_id: Mapped[int | None] = mapped_column(ForeignKey("households.id"))  # NULL: thao tác hệ thống
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    action: Mapped[str] = mapped_column(String(50))
    table_name: Mapped[str] = mapped_column(String(100))
    record_id: Mapped[int | None] = mapped_column(BigInteger)
    before_value: Mapped[dict | None] = mapped_column(JSONB)
    after_value: Mapped[dict | None] = mapped_column(JSONB)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
