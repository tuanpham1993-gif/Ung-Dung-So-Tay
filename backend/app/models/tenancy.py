"""Bảng: vehicle_types (đợt 2), tenancies và tenancy_vehicles (đợt 3). Căn cứ SRS mục 5, FR-ROOM-02, BR-16."""

from datetime import date

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    Date,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    text,
)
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


REFUND_DECISIONS = ("refund", "no_refund")


class Tenancy(TimestampMixin, Base):
    """Mỗi lượt thuê một bản ghi; tối đa một lượt đang hiệu lực (end_date NULL) mỗi phòng.

    Các cột hoàn cọc dùng cho FR-ROOM-09 (làm ở đợt sau); du di bắt buộc có ghi chú (BR-22).
    """

    __tablename__ = "tenancies"
    __table_args__ = (
        CheckConstraint("people_count >= 1", name="ck_tenancies_people"),
        CheckConstraint("deposit >= 0", name="ck_tenancies_deposit"),
        CheckConstraint("end_date IS NULL OR end_date >= start_date", name="ck_tenancies_dates"),
        CheckConstraint(
            f"refund_decision IS NULL OR refund_decision IN {REFUND_DECISIONS!r}", name="ck_tenancies_refund_decision"
        ),
        CheckConstraint("refund_amount IS NULL OR refund_amount >= 0", name="ck_tenancies_refund_amount"),
        CheckConstraint(
            "NOT refund_waived OR (refund_note IS NOT NULL AND refund_note <> '')", name="ck_tenancies_waiver_note"
        ),
        CheckConstraint("damage_deduction >= 0", name="ck_tenancies_damage_deduction"),
        CheckConstraint("penalty_amount >= 0", name="ck_tenancies_penalty_amount"),
        CheckConstraint(
            "damage_deduction = 0 OR (damage_note IS NOT NULL AND damage_note <> '')", name="ck_tenancies_damage_note"
        ),
        Index("ix_tenancies_household_id", "household_id"),
        Index("ix_tenancies_room_id", "room_id"),
        Index("uq_tenancies_room_active", "room_id", unique=True, postgresql_where=text("end_date IS NULL")),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    household_id: Mapped[int] = mapped_column(ForeignKey("households.id"))
    room_id: Mapped[int] = mapped_column(ForeignKey("rooms.id"))
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))  # tài khoản người thuê (FR-AUTH-03)
    display_name: Mapped[str] = mapped_column(String(100))
    phone: Mapped[str | None] = mapped_column(String(20))
    people_count: Mapped[int] = mapped_column(Integer, server_default="1")
    start_date: Mapped[date] = mapped_column(Date)
    notice_date: Mapped[date | None] = mapped_column(Date)  # ngày người thuê báo trả phòng
    end_date: Mapped[date | None] = mapped_column(Date)  # ngày trả phòng; NULL = đang ở
    deposit: Mapped[int] = mapped_column(BigInteger, server_default="0")
    refund_decision: Mapped[str | None] = mapped_column(String(20))
    refund_amount: Mapped[int | None] = mapped_column(BigInteger)
    refund_waived: Mapped[bool] = mapped_column(Boolean, server_default=text("false"))  # chủ nhà du di
    refund_note: Mapped[str | None] = mapped_column(Text)
    damage_deduction: Mapped[int] = mapped_column(BigInteger, server_default="0")  # khấu trừ hư hỏng (BR-06)
    damage_note: Mapped[str | None] = mapped_column(Text)
    # Trừ vào cọc vì không báo trước đủ ngày (% cọc) hoặc phí khi có lý do chính đáng.
    penalty_amount: Mapped[int] = mapped_column(BigInteger, server_default="0")
    contract_image_url: Mapped[str | None] = mapped_column(String(500))


class TenancyVehicle(TimestampMixin, Base):
    """Xe của người thuê theo loại; số xe từng loại tính từ các dòng đang hiệu lực (BR-16)."""

    __tablename__ = "tenancy_vehicles"
    __table_args__ = (
        CheckConstraint("end_date IS NULL OR end_date >= start_date", name="ck_tenancy_vehicles_dates"),
        Index("ix_tenancy_vehicles_household_id", "household_id"),
        Index("ix_tenancy_vehicles_tenancy_id", "tenancy_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    household_id: Mapped[int] = mapped_column(ForeignKey("households.id"))
    tenancy_id: Mapped[int] = mapped_column(ForeignKey("tenancies.id"))
    vehicle_type_id: Mapped[int] = mapped_column(ForeignKey("vehicle_types.id"))
    plate: Mapped[str | None] = mapped_column(String(20))
    start_date: Mapped[date] = mapped_column(Date)
    end_date: Mapped[date | None] = mapped_column(Date)
