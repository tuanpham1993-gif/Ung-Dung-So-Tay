"""Truy vấn đồng hồ điện nước và phòng dùng đồng hồ.

Yêu cầu: FR-SET-05, BR-13. Phụ trách: Tuấn.
Mọi truy vấn PHẢI lọc theo household_id của người gọi.
"""

from sqlalchemy import delete, select

from app.models import Meter, MeterRoom
from app.repositories.base import BaseRepository


class MetersRepository(BaseRepository):
    def list_meters(self, hid: int, include_inactive: bool = False) -> list[Meter]:
        stmt = select(Meter).where(Meter.household_id == hid)
        if not include_inactive:
            stmt = stmt.where(Meter.active.is_(True))
        return list(self.db.scalars(stmt.order_by(Meter.id)))

    def get_meter(self, hid: int, meter_id: int) -> Meter | None:
        return self.db.scalars(select(Meter).where(Meter.household_id == hid, Meter.id == meter_id)).first()

    def name_taken(self, hid: int, name: str, except_id: int | None = None) -> bool:
        stmt = select(Meter.id).where(Meter.household_id == hid, Meter.name == name)
        if except_id is not None:
            stmt = stmt.where(Meter.id != except_id)
        return self.db.scalars(stmt).first() is not None

    def add_meter(self, hid: int, **fields) -> Meter:
        obj = Meter(household_id=hid, **fields)
        self.db.add(obj)
        self.db.flush()
        return obj

    def list_meter_rooms(self, hid: int, meter_ids: list[int] | None = None) -> list[MeterRoom]:
        stmt = select(MeterRoom).where(MeterRoom.household_id == hid)
        if meter_ids is not None:
            stmt = stmt.where(MeterRoom.meter_id.in_(meter_ids))
        return list(self.db.scalars(stmt.order_by(MeterRoom.id)))

    def rooms_on_other_active_meters(
        self, hid: int, meter_type: str, room_ids: list[int], except_meter_id: int | None
    ) -> list[tuple[int, str]]:
        """(room_id, tên đồng hồ) của phòng đã gắn đồng hồ đang dùng khác cùng loại điện/nước."""
        stmt = (
            select(MeterRoom.room_id, Meter.name)
            .join(Meter, Meter.id == MeterRoom.meter_id)
            .where(
                MeterRoom.household_id == hid,
                Meter.household_id == hid,
                Meter.meter_type == meter_type,
                Meter.active.is_(True),
                MeterRoom.room_id.in_(room_ids),
            )
        )
        if except_meter_id is not None:
            stmt = stmt.where(Meter.id != except_meter_id)
        return [(r, n) for r, n in self.db.execute(stmt)]

    def replace_rooms(self, hid: int, meter_id: int, items: list[tuple[int, int | None]]) -> None:
        self.db.execute(delete(MeterRoom).where(MeterRoom.household_id == hid, MeterRoom.meter_id == meter_id))
        for room_id, ratio in items:
            self.db.add(MeterRoom(household_id=hid, meter_id=meter_id, room_id=room_id, ratio_bp=ratio))
        self.db.flush()
