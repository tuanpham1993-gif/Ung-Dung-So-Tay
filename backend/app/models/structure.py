"""Bảng: buildings, floors, rooms. Căn cứ SRS mục 5, FR-SET-02, FR-SET-09, BR-19.

Dãy và lầu là cấp tùy chọn: rooms.building_id, rooms.floor_id cho phép NULL.
"""

from sqlalchemy import BigInteger, CheckConstraint, ForeignKey, Index, Integer, SmallInteger, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin

ROOM_TYPES = ("rental", "family", "vacant", "inactive")


class Building(TimestampMixin, Base):
    __tablename__ = "buildings"
    __table_args__ = (
        UniqueConstraint("household_id", "name", name="uq_buildings_household_name"),
        Index("ix_buildings_household_id", "household_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    household_id: Mapped[int] = mapped_column(ForeignKey("households.id"))
    name: Mapped[str] = mapped_column(String(100))
    sort_order: Mapped[int] = mapped_column(Integer, server_default="0")


class Floor(TimestampMixin, Base):
    __tablename__ = "floors"
    __table_args__ = (
        UniqueConstraint(
            "household_id",
            "building_id",
            "name",
            name="uq_floors_household_building_name",
            postgresql_nulls_not_distinct=True,
        ),
        Index("ix_floors_household_id", "household_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    household_id: Mapped[int] = mapped_column(ForeignKey("households.id"))
    building_id: Mapped[int | None] = mapped_column(ForeignKey("buildings.id"))
    name: Mapped[str] = mapped_column(String(100))
    sort_order: Mapped[int] = mapped_column(Integer, server_default="0")


class RoomCategory(TimestampMixin, Base):
    """Loại phòng của hộ (vd Phòng lớn, Phòng nhỏ, Phòng ban công): chọn từ danh sách khi thiết lập phòng.

    `max_people` chặn số người khi nhận người thuê; `suggested_rent` chỉ để điền sẵn giá tiền phòng, giá thật vẫn
    nằm ở lịch sử giá của khoản tiền phòng (BR-17).
    """

    __tablename__ = "room_categories"
    __table_args__ = (
        UniqueConstraint("household_id", "name", name="uq_room_categories_household_name"),
        CheckConstraint("max_people IS NULL OR max_people BETWEEN 1 AND 50", name="ck_room_categories_max_people"),
        CheckConstraint("suggested_rent IS NULL OR suggested_rent >= 0", name="ck_room_categories_suggested_rent"),
        Index("ix_room_categories_household_id", "household_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    household_id: Mapped[int] = mapped_column(ForeignKey("households.id"))
    name: Mapped[str] = mapped_column(String(50))
    max_people: Mapped[int | None] = mapped_column(SmallInteger)
    suggested_rent: Mapped[int | None] = mapped_column(BigInteger)
    sort_order: Mapped[int] = mapped_column(Integer, server_default="0")


class Room(TimestampMixin, Base):
    """Tiền phòng không nằm ở đây: nó là khoản phí `is_rent` trong fee_templates để dùng chung lịch sử giá (BR-17)."""

    __tablename__ = "rooms"
    __table_args__ = (
        UniqueConstraint("household_id", "code", name="uq_rooms_household_code"),
        CheckConstraint(f"type IN {ROOM_TYPES!r}", name="ck_rooms_type"),
        Index("ix_rooms_household_id", "household_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    household_id: Mapped[int] = mapped_column(ForeignKey("households.id"))
    building_id: Mapped[int | None] = mapped_column(ForeignKey("buildings.id"))
    floor_id: Mapped[int | None] = mapped_column(ForeignKey("floors.id"))
    code: Mapped[str] = mapped_column(String(50))
    type: Mapped[str] = mapped_column(String(20), server_default="rental")
    category_id: Mapped[int | None] = mapped_column(ForeignKey("room_categories.id"))
    sort_order: Mapped[int] = mapped_column(Integer, server_default="0")
