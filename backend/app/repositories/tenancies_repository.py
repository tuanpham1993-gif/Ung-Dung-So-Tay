"""Truy vấn lượt thuê và xe của người thuê.

Yêu cầu: FR-ROOM-02, FR-ROOM-09, BR-06, BR-20, BR-22. Phụ trách: Tuấn.
Mọi truy vấn PHẢI lọc theo household_id của người gọi.
"""
from datetime import date

from sqlalchemy import or_, select

from app.models import Tenancy, TenancyVehicle, VehicleType
from app.repositories.base import BaseRepository


class TenanciesRepository(BaseRepository):
    def list_active(self, hid: int) -> list[Tenancy]:
        stmt = select(Tenancy).where(Tenancy.household_id == hid, Tenancy.end_date.is_(None))
        return list(self.db.scalars(stmt.order_by(Tenancy.room_id)))

    def get(self, hid: int, tenancy_id: int) -> Tenancy | None:
        return self.db.scalars(select(Tenancy).where(Tenancy.household_id == hid, Tenancy.id == tenancy_id)).first()

    def get_active_by_room(self, hid: int, room_id: int) -> Tenancy | None:
        stmt = select(Tenancy).where(Tenancy.household_id == hid, Tenancy.room_id == room_id,
                                     Tenancy.end_date.is_(None))
        return self.db.scalars(stmt).first()

    def get_for_period(self, hid: int, room_id: int, period_start: date, period_end: date) -> Tenancy | None:
        """Lượt thuê của phòng giao với [period_start, period_end]: vào ở trước hết kỳ và chưa ra trước đầu kỳ."""
        stmt = select(Tenancy).where(
            Tenancy.household_id == hid, Tenancy.room_id == room_id, Tenancy.start_date <= period_end,
            or_(Tenancy.end_date.is_(None), Tenancy.end_date >= period_start))
        return self.db.scalars(stmt.order_by(Tenancy.start_date.desc())).first()

    def add(self, hid: int, **fields) -> Tenancy:
        obj = Tenancy(household_id=hid, **fields)
        self.db.add(obj)
        self.db.flush()
        return obj

    def list_vehicles(self, hid: int, tenancy_ids: list[int], active_only: bool = True) -> list[TenancyVehicle]:
        if not tenancy_ids:
            return []
        stmt = select(TenancyVehicle).where(TenancyVehicle.household_id == hid,
                                            TenancyVehicle.tenancy_id.in_(tenancy_ids))
        if active_only:
            stmt = stmt.where(TenancyVehicle.end_date.is_(None))
        return list(self.db.scalars(stmt.order_by(TenancyVehicle.id)))

    def get_vehicle(self, hid: int, tenancy_id: int, vehicle_id: int) -> TenancyVehicle | None:
        stmt = select(TenancyVehicle).where(
            TenancyVehicle.household_id == hid, TenancyVehicle.tenancy_id == tenancy_id,
            TenancyVehicle.id == vehicle_id, TenancyVehicle.end_date.is_(None))
        return self.db.scalars(stmt).first()

    def add_vehicle(self, hid: int, **fields) -> TenancyVehicle:
        obj = TenancyVehicle(household_id=hid, **fields)
        self.db.add(obj)
        self.db.flush()
        return obj

    def vehicle_types_by_ids(self, hid: int, ids: list[int]) -> list[VehicleType]:
        if not ids:
            return []
        return list(self.db.scalars(select(VehicleType).where(VehicleType.household_id == hid,
                                                              VehicleType.id.in_(ids))))
