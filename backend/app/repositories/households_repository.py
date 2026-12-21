"""Truy vấn thiết lập nhà: hộ, dãy, lầu, phòng, loại xe.

Yêu cầu: FR-SET-01, 02, 06, 09, BR-19. Phụ trách: Tuấn.
Mọi truy vấn PHẢI lọc theo household_id của người gọi.
"""

from sqlalchemy import delete, func, select
from sqlalchemy.exc import IntegrityError

from app.core.errors import AppError
from app.models import (
    BillingPeriod,
    Building,
    FeePriceHistory,
    Floor,
    Household,
    Invoice,
    Membership,
    MeterRoom,
    Room,
    RoomCategory,
    RoomFee,
    User,
    VehicleType,
)
from app.repositories.base import BaseRepository


class HouseholdsRepository(BaseRepository):
    # --- hộ ---
    def get_household(self, household_id: int) -> Household | None:
        return self.db.get(Household, household_id)

    def get_household_for_update(self, household_id: int) -> Household | None:
        """Khóa dòng hộ: hai người đổi hay xác nhận ngày chốt cùng lúc phải xếp hàng (BR-27)."""
        return self.db.scalar(select(Household).where(Household.id == household_id).with_for_update())

    def has_sent_invoice_in_month(self, hid: int, year: int, month: int) -> bool:
        """Tháng này đã có hóa đơn nào gửi đi (đã gửi, trả một phần, đã thu) chưa."""
        return (
            self.db.scalar(
                select(Invoice.id)
                .join(BillingPeriod, BillingPeriod.id == Invoice.period_id)
                .where(
                    Invoice.household_id == hid,
                    BillingPeriod.household_id == hid,
                    BillingPeriod.year == year,
                    BillingPeriod.month == month,
                    Invoice.status.in_(("sent", "partially_paid", "paid")),
                )
                .limit(1)
            )
            is not None
        )

    # --- dãy ---
    def list_buildings(self, hid: int) -> list[Building]:
        return list(
            self.db.scalars(
                select(Building).where(Building.household_id == hid).order_by(Building.sort_order, Building.id)
            )
        )

    def get_building(self, hid: int, building_id: int) -> Building | None:
        return self.db.scalars(select(Building).where(Building.household_id == hid, Building.id == building_id)).first()

    def add_building(self, hid: int, name: str) -> Building:
        obj = Building(household_id=hid, name=name, sort_order=self._next_order(Building, hid))
        self.db.add(obj)
        self.db.flush()
        return obj

    def count_children_of_building(self, hid: int, building_id: int) -> int:
        floors = self.db.scalar(
            select(func.count()).select_from(Floor).where(Floor.household_id == hid, Floor.building_id == building_id)
        )
        rooms = self.db.scalar(
            select(func.count()).select_from(Room).where(Room.household_id == hid, Room.building_id == building_id)
        )
        return (floors or 0) + (rooms or 0)

    # --- lầu ---
    def list_floors(self, hid: int) -> list[Floor]:
        return list(
            self.db.scalars(select(Floor).where(Floor.household_id == hid).order_by(Floor.sort_order, Floor.id))
        )

    def get_floor(self, hid: int, floor_id: int) -> Floor | None:
        return self.db.scalars(select(Floor).where(Floor.household_id == hid, Floor.id == floor_id)).first()

    def add_floor(self, hid: int, name: str, building_id: int | None) -> Floor:
        obj = Floor(household_id=hid, name=name, building_id=building_id, sort_order=self._next_order(Floor, hid))
        self.db.add(obj)
        self.db.flush()
        return obj

    def count_rooms_of_floor(self, hid: int, floor_id: int) -> int:
        return (
            self.db.scalar(
                select(func.count()).select_from(Room).where(Room.household_id == hid, Room.floor_id == floor_id)
            )
            or 0
        )

    # --- phòng ---
    def list_rooms(self, hid: int) -> list[Room]:
        return list(self.db.scalars(select(Room).where(Room.household_id == hid).order_by(Room.sort_order, Room.id)))

    def get_room(self, hid: int, room_id: int) -> Room | None:
        return self.db.scalars(select(Room).where(Room.household_id == hid, Room.id == room_id)).first()

    def rooms_by_ids(self, hid: int, room_ids: list[int]) -> list[Room]:
        if not room_ids:
            return []
        return list(self.db.scalars(select(Room).where(Room.household_id == hid, Room.id.in_(room_ids))))

    def room_code_taken(self, hid: int, code: str, except_id: int | None = None) -> bool:
        stmt = select(Room.id).where(Room.household_id == hid, Room.code == code)
        if except_id is not None:
            stmt = stmt.where(Room.id != except_id)
        return self.db.scalars(stmt).first() is not None

    def add_room(
        self,
        hid: int,
        code: str,
        type_: str,
        building_id: int | None,
        floor_id: int | None,
        category_id: int | None = None,
    ) -> Room:
        obj = Room(
            household_id=hid,
            code=code,
            type=type_,
            building_id=building_id,
            floor_id=floor_id,
            category_id=category_id,
            sort_order=self._next_order(Room, hid),
        )
        self.db.add(obj)
        self.db.flush()
        return obj

    def delete_room(self, hid: int, room: Room) -> None:
        """Xóa phòng cùng cấu hình của nó. Phòng đã có lượt thuê/hóa đơn thì giữ lại (BR-19): trả 409."""
        try:
            with self.db.begin_nested():
                self.db.execute(delete(RoomFee).where(RoomFee.household_id == hid, RoomFee.room_id == room.id))
                self.db.execute(delete(MeterRoom).where(MeterRoom.household_id == hid, MeterRoom.room_id == room.id))
                self.db.execute(
                    delete(FeePriceHistory).where(
                        FeePriceHistory.household_id == hid, FeePriceHistory.room_id == room.id
                    )
                )
                self.db.delete(room)
                self.db.flush()
        except IntegrityError as exc:
            raise AppError(409, "Phòng đã có dữ liệu thuê hoặc hóa đơn, hãy chuyển sang 'Ngưng sử dụng'") from exc

    # --- loại xe ---
    # --- loại phòng ---
    def list_room_categories(self, hid: int) -> list[RoomCategory]:
        stmt = select(RoomCategory).where(RoomCategory.household_id == hid)
        return list(self.db.scalars(stmt.order_by(RoomCategory.sort_order, RoomCategory.id)))

    def get_room_category(self, hid: int, cat_id: int) -> RoomCategory | None:
        return self.db.scalars(
            select(RoomCategory).where(RoomCategory.household_id == hid, RoomCategory.id == cat_id)
        ).first()

    def room_category_name_taken(self, hid: int, name: str, except_id: int | None = None) -> bool:
        stmt = select(RoomCategory.id).where(RoomCategory.household_id == hid, RoomCategory.name == name)
        if except_id is not None:
            stmt = stmt.where(RoomCategory.id != except_id)
        return self.db.scalars(stmt).first() is not None

    def add_room_category(self, hid: int, **fields) -> RoomCategory:
        obj = RoomCategory(household_id=hid, sort_order=self._next_order(RoomCategory, hid), **fields)
        self.db.add(obj)
        self.db.flush()
        return obj

    def room_category_in_use(self, hid: int, cat_id: int) -> bool:
        stmt = select(Room.id).where(Room.household_id == hid, Room.category_id == cat_id)
        return self.db.scalars(stmt).first() is not None

    def delete_room_category(self, obj: RoomCategory) -> None:
        self.db.delete(obj)
        self.db.flush()

    def list_vehicle_types(self, hid: int, active_only: bool = False) -> list[VehicleType]:
        stmt = select(VehicleType).where(VehicleType.household_id == hid)
        if active_only:
            stmt = stmt.where(VehicleType.active.is_(True))
        return list(self.db.scalars(stmt.order_by(VehicleType.sort_order, VehicleType.id)))

    def get_vehicle_type(self, hid: int, vt_id: int) -> VehicleType | None:
        return self.db.scalars(
            select(VehicleType).where(VehicleType.household_id == hid, VehicleType.id == vt_id)
        ).first()

    def vehicle_name_taken(self, hid: int, name: str, except_id: int | None = None) -> bool:
        stmt = select(VehicleType.id).where(VehicleType.household_id == hid, VehicleType.name == name)
        if except_id is not None:
            stmt = stmt.where(VehicleType.id != except_id)
        return self.db.scalars(stmt).first() is not None

    def add_vehicle_type(self, hid: int, name: str, monthly_price: int) -> VehicleType:
        obj = VehicleType(
            household_id=hid, name=name, monthly_price=monthly_price, sort_order=self._next_order(VehicleType, hid)
        )
        self.db.add(obj)
        self.db.flush()
        return obj

    def _next_order(self, model, hid: int) -> int:
        current = self.db.scalar(select(func.max(model.sort_order)).where(model.household_id == hid))
        return 0 if current is None else current + 1

    # --- đăng ký nhà (F02): chống trùng địa chỉ giữa các nhà ---
    def lock_user(self, user_id: int) -> None:
        """Khóa dòng người dùng tới hết giao dịch: hai tab đăng ký cùng lúc phải xếp hàng."""
        self.db.execute(select(User.id).where(User.id == user_id).with_for_update())

    def owned_households(self, user_id: int, except_hid: int) -> list[Household]:
        stmt = (
            select(Household)
            .join(Membership, Membership.household_id == Household.id)
            .where(Membership.user_id == user_id, Membership.role == "owner", Household.id != except_hid)
        )
        return list(self.db.scalars(stmt))

    def other_owner_has_address(self, user_id: int, key: str) -> bool:
        """Có nhà của chủ KHÁC cùng địa chỉ (chỉ để ghi nhật ký cho quản trị, không chặn)."""
        stmt = (
            select(Household.id)
            .join(Membership, Membership.household_id == Household.id)
            .where(Household.address_key == key, Membership.role == "owner", Membership.user_id != user_id)
            .limit(1)
        )
        return self.db.scalars(stmt).first() is not None
