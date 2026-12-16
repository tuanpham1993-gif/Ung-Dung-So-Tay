"""Bảng: fee_templates, room_fees, fee_price_history. Căn cứ SRS mục 5, FR-SET-03/04/08, BR-02, BR-17.

Giá lưu hoàn toàn trong fee_price_history (một nguồn duy nhất). Phân giải giá của phòng ở kỳ P:
bản ghi mới nhất có effective_from <= P, ưu tiên cấp phòng > lầu > dãy > chung của hộ.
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
    UniqueConstraint,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin

CALC_METHODS = ("meter", "utility_bill_split", "per_person", "per_room", "per_vehicle", "fixed", "one_time")
SCOPE_TYPES = ("household", "building", "floor")


class FeeTemplate(TimestampMixin, Base):
    """Khoản phí của hộ. `meter_type` cho biết khoản theo chỉ số/hóa đơn điện lực đọc đồng hồ điện hay nước."""

    __tablename__ = "fee_templates"
    __table_args__ = (
        UniqueConstraint("household_id", "name", name="uq_fee_templates_household_name"),
        CheckConstraint(f"calc_method IN {CALC_METHODS!r}", name="ck_fee_templates_calc_method"),
        CheckConstraint(f"scope_type IN {SCOPE_TYPES!r}", name="ck_fee_templates_scope_type"),
        CheckConstraint(
            "(scope_type = 'household' AND building_id IS NULL AND floor_id IS NULL)"
            " OR (scope_type = 'building' AND building_id IS NOT NULL AND floor_id IS NULL)"
            " OR (scope_type = 'floor' AND floor_id IS NOT NULL AND building_id IS NULL)",
            name="ck_fee_templates_scope_target",
        ),
        CheckConstraint(
            "(calc_method IN ('meter', 'utility_bill_split')) = (meter_type IS NOT NULL)",
            name="ck_fee_templates_meter_type",
        ),
        CheckConstraint("meter_type IN ('electric', 'water')", name="ck_fee_templates_meter_type_value"),
        CheckConstraint(
            "calc_method <> 'utility_bill_split' OR meter_type = 'electric'",
            name="ck_fee_templates_utility_bill_electric",
        ),
        CheckConstraint("NOT is_rent OR calc_method = 'per_room'", name="ck_fee_templates_rent_per_room"),
        Index("ix_fee_templates_household_id", "household_id"),
        Index("uq_fee_templates_one_rent", "household_id", unique=True, postgresql_where=text("is_rent")),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    household_id: Mapped[int] = mapped_column(ForeignKey("households.id"))
    name: Mapped[str] = mapped_column(String(100))
    calc_method: Mapped[str] = mapped_column(String(30))
    meter_type: Mapped[str | None] = mapped_column(String(10))
    is_rent: Mapped[bool] = mapped_column(Boolean, server_default=text("false"))
    prorate: Mapped[bool] = mapped_column(Boolean, server_default=text("false"))  # BR-15
    scope_type: Mapped[str] = mapped_column(String(20), server_default="household")
    building_id: Mapped[int | None] = mapped_column(ForeignKey("buildings.id"))
    floor_id: Mapped[int | None] = mapped_column(ForeignKey("floors.id"))
    sort_order: Mapped[int] = mapped_column(Integer, server_default="0")
    active: Mapped[bool] = mapped_column(Boolean, server_default=text("true"))


class RoomFee(TimestampMixin, Base):
    """Bật/tắt một khoản phí cho riêng một phòng, ghi đè phạm vi áp dụng. Giá riêng nằm ở fee_price_history."""

    __tablename__ = "room_fees"
    __table_args__ = (
        UniqueConstraint("room_id", "fee_template_id", name="uq_room_fees_room_fee"),
        Index("ix_room_fees_household_id", "household_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    household_id: Mapped[int] = mapped_column(ForeignKey("households.id"))
    room_id: Mapped[int] = mapped_column(ForeignKey("rooms.id"))
    fee_template_id: Mapped[int] = mapped_column(ForeignKey("fee_templates.id"))
    enabled: Mapped[bool] = mapped_column(Boolean)


class FeePriceHistory(TimestampMixin, Base):
    """Đơn giá có hiệu lực từ một kỳ (ngày đầu tháng). Tối đa một trong building_id/floor_id/room_id."""

    __tablename__ = "fee_price_history"
    __table_args__ = (
        UniqueConstraint(
            "fee_template_id",
            "building_id",
            "floor_id",
            "room_id",
            "effective_from",
            name="uq_fee_price_history_target_period",
            postgresql_nulls_not_distinct=True,
        ),
        CheckConstraint("unit_price >= 0", name="ck_fee_price_history_price"),
        CheckConstraint("EXTRACT(DAY FROM effective_from) = 1", name="ck_fee_price_history_first_day"),
        CheckConstraint("num_nonnulls(building_id, floor_id, room_id) <= 1", name="ck_fee_price_history_one_target"),
        Index("ix_fee_price_history_household_id", "household_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    household_id: Mapped[int] = mapped_column(ForeignKey("households.id"))
    fee_template_id: Mapped[int] = mapped_column(ForeignKey("fee_templates.id"))
    building_id: Mapped[int | None] = mapped_column(ForeignKey("buildings.id"))
    floor_id: Mapped[int | None] = mapped_column(ForeignKey("floors.id"))
    room_id: Mapped[int | None] = mapped_column(ForeignKey("rooms.id"))
    unit_price: Mapped[int] = mapped_column(BigInteger)
    effective_from: Mapped[date] = mapped_column(Date)
