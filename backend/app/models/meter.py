"""Bảng: meters, meter_rooms, meter_readings, utility_bills.

Căn cứ SRS mục 5, FR-SET-05, FR-ROOM-03/11, BR-01, BR-13, BR-14.
"""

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


class MeterReading(TimestampMixin, Base):
    """Chỉ số của một đồng hồ (BR-01).

    kind = period_end: chỉ số cuối kỳ, mỗi đồng hồ một bản ghi mỗi kỳ.
    kind = move_out: chỉ số ghi ngày người thuê trả phòng giữa kỳ (hóa đơn cuối kỳ); người thuê sau
    trong cùng kỳ chỉ trả phần từ chỉ số này đến chỉ số cuối kỳ.

    Bình thường: reading >= previous_reading, số dùng = reading − previous_reading.
    Thay đồng hồ (reading < previous_reading): bắt buộc lý do và chỉ số đầu của đồng hồ mới;
    số dùng = (old_meter_end − previous_reading) + (reading − new_meter_start).
    """

    __tablename__ = "meter_readings"
    __table_args__ = (
        CheckConstraint("kind IN ('period_end', 'move_out', 'move_in')", name="ck_meter_readings_kind"),
        CheckConstraint(
            "(kind IN ('move_out', 'move_in')) = (tenancy_id IS NOT NULL)", name="ck_meter_readings_move_out_tenancy"
        ),
        Index(
            "uq_meter_readings_meter_period",
            "meter_id",
            "period_id",
            unique=True,
            postgresql_where=text("kind = 'period_end'"),
        ),
        Index(
            "uq_meter_readings_meter_tenancy",
            "meter_id",
            "tenancy_id",
            unique=True,
            postgresql_where=text("kind = 'move_out'"),
        ),
        Index(
            "uq_meter_readings_meter_move_in",
            "meter_id",
            "tenancy_id",
            unique=True,
            postgresql_where=text("kind = 'move_in'"),
        ),
        CheckConstraint("previous_reading >= 0 AND reading >= 0", name="ck_meter_readings_non_negative"),
        CheckConstraint(
            "(replacement_reason IS NULL AND new_meter_start IS NULL AND old_meter_end IS NULL"
            " AND reading >= previous_reading)"
            " OR (replacement_reason IS NOT NULL AND replacement_reason <> ''"
            " AND new_meter_start IS NOT NULL AND old_meter_end IS NOT NULL"
            " AND old_meter_end >= previous_reading AND reading >= new_meter_start)",
            name="ck_meter_readings_replacement",
        ),
        Index("ix_meter_readings_household_id", "household_id"),
        Index("ix_meter_readings_period_id", "period_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    household_id: Mapped[int] = mapped_column(ForeignKey("households.id"))
    meter_id: Mapped[int] = mapped_column(ForeignKey("meters.id"))
    period_id: Mapped[int] = mapped_column(ForeignKey("billing_periods.id"))
    kind: Mapped[str] = mapped_column(String(20), server_default="period_end")
    tenancy_id: Mapped[int | None] = mapped_column(ForeignKey("tenancies.id"))  # chỉ với move_out, move_in
    previous_reading: Mapped[int] = mapped_column(BigInteger)
    reading: Mapped[int] = mapped_column(BigInteger)
    read_on: Mapped[date] = mapped_column(Date)
    replacement_reason: Mapped[str | None] = mapped_column(Text)
    old_meter_end: Mapped[int | None] = mapped_column(BigInteger)  # chỉ số cuối của đồng hồ cũ lúc tháo
    new_meter_start: Mapped[int | None] = mapped_column(BigInteger)  # chỉ số đầu của đồng hồ mới
    # Phòng đã "Gửi trước tiền phòng": lần chốt này chưa thu, lần sau tính gộp.
    skipped_by_invoice_id: Mapped[int | None] = mapped_column(ForeignKey("invoices.id"))


class UtilityBill(TimestampMixin, Base):
    """Hóa đơn điện lực của kỳ (BR-14, BR-21). meter_id NULL = hóa đơn chung cả nhà."""

    __tablename__ = "utility_bills"
    __table_args__ = (
        UniqueConstraint(
            "household_id",
            "period_id",
            "meter_id",
            name="uq_utility_bills_household_period_meter",
            postgresql_nulls_not_distinct=True,
        ),
        CheckConstraint("total_amount >= 0", name="ck_utility_bills_total_amount"),
        CheckConstraint("total_kwh > 0", name="ck_utility_bills_total_kwh"),
        Index("ix_utility_bills_household_id", "household_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    household_id: Mapped[int] = mapped_column(ForeignKey("households.id"))
    period_id: Mapped[int] = mapped_column(ForeignKey("billing_periods.id"))
    meter_id: Mapped[int | None] = mapped_column(ForeignKey("meters.id"))
    total_amount: Mapped[int] = mapped_column(BigInteger)
    total_kwh: Mapped[int] = mapped_column(BigInteger)
    image_url: Mapped[str | None] = mapped_column(String(500))
