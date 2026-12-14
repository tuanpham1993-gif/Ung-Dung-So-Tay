"""Bảng: vehicle_types (đợt 2), tenancies và tenancy_vehicles (đợt 3). Căn cứ SRS mục 5, FR-SET-06, BR-16."""
from sqlalchemy import BigInteger, Boolean, CheckConstraint, ForeignKey, Index, Integer, String, UniqueConstraint, text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin


class VehicleType(TimestampMixin, Base):
    """Danh mục loại xe và giá giữ xe/tháng do hộ tự đặt. Tên và giá là dữ liệu của hộ, không có mặc định."""

    __tablename__ = "vehicle_types"
    __table_args__ = (
        UniqueConstraint("household_id", "name", name="uq_vehicle_types_household_name"),
        CheckConstraint("monthly_price >= 0", name="ck_vehicle_types_price"),
        Index("ix_vehicle_types_household_id", "household_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    household_id: Mapped[int] = mapped_column(ForeignKey("households.id"))
    name: Mapped[str] = mapped_column(String(100))
    monthly_price: Mapped[int] = mapped_column(BigInteger)
    sort_order: Mapped[int] = mapped_column(Integer, server_default="0")
    active: Mapped[bool] = mapped_column(Boolean, server_default=text("true"))
