"""Bảng: meters, meter_rooms (đợt 2); utility_bills, meter_readings (đợt 3). Căn cứ SRS mục 5, FR-SET-05, BR-13."""

from sqlalchemy import BigInteger, Boolean, CheckConstraint, ForeignKey, Index, Integer, String, UniqueConstraint, text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin


class Meter(TimestampMixin, Base):
    """Đồng hồ là đối tượng riêng. Kiểu chung bắt buộc có cách chia (đều/theo người/tỉ lệ)."""

    __tablename__ = "meters"
    __table_args__ = (
        UniqueConstraint("household_id", "name", name="uq_meters_household_name"),
        CheckConstraint("meter_type IN ('electric', 'water')", name="ck_meters_meter_type"),
        CheckConstraint("kind IN ('private', 'shared')", name="ck_meters_kind"),
        CheckConstraint("split_method IN ('equal', 'by_people', 'by_ratio')", name="ck_meters_split_method"),
        CheckConstraint("(kind = 'shared') = (split_method IS NOT NULL)", name="ck_meters_split_for_shared"),
        CheckConstraint("pricing_mode IN ('fixed', 'utility_bill')", name="ck_meters_pricing_mode"),
        CheckConstraint("meter_type = 'electric' OR pricing_mode = 'fixed'", name="ck_meters_utility_bill_electric"),
        CheckConstraint("initial_reading >= 0", name="ck_meters_initial_reading"),
        Index("ix_meters_household_id", "household_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    household_id: Mapped[int] = mapped_column(ForeignKey("households.id"))
    name: Mapped[str] = mapped_column(String(100))
    meter_type: Mapped[str] = mapped_column(String(10))
    kind: Mapped[str] = mapped_column(String(10), server_default="private")
    split_method: Mapped[str | None] = mapped_column(String(10))
    pricing_mode: Mapped[str] = mapped_column(String(20), server_default="fixed")  # BR-09 / BR-14
    initial_reading: Mapped[int] = mapped_column(BigInteger, server_default="0")  # chỉ số cũ của kỳ đầu tiên
    active: Mapped[bool] = mapped_column(Boolean, server_default=text("true"))


class MeterRoom(TimestampMixin, Base):
    """Phòng dùng đồng hồ nào. ratio_bp: tỉ lệ theo phần vạn (10000 = 100%), chỉ dùng khi chia theo tỉ lệ."""

    __tablename__ = "meter_rooms"
    __table_args__ = (
        UniqueConstraint("meter_id", "room_id", name="uq_meter_rooms_meter_room"),
        CheckConstraint("ratio_bp > 0", name="ck_meter_rooms_ratio"),
        Index("ix_meter_rooms_household_id", "household_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    household_id: Mapped[int] = mapped_column(ForeignKey("households.id"))
    meter_id: Mapped[int] = mapped_column(ForeignKey("meters.id"))
    room_id: Mapped[int] = mapped_column(ForeignKey("rooms.id"))
    ratio_bp: Mapped[int | None] = mapped_column(Integer)
