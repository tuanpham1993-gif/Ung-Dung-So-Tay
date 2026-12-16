"""Thiết lập nhà: cài đặt hộ, dãy, lầu, phòng, loại xe.

Yêu cầu: FR-SET-01, 02, 06, 07, 09, BR-19. Phụ trách: Tuấn.
Quyền do dependency ở router kiểm tra; ở đây household_id luôn là của người gọi.
"""

from datetime import UTC, datetime

from app.core.errors import AppError, not_found
from app.models import Building, Floor, Household, Room, RoomCategory, VehicleType
from app.repositories.households_repository import HouseholdsRepository
from app.schemas.households import (
    BuildingIn,
    FloorIn,
    FloorUpdate,
    HouseholdOut,
    HouseholdUpdate,
    RoomCategoryIn,
    RoomCategoryUpdate,
    RoomIn,
    RoomUpdate,
    StructureBulkIn,
    StructureOut,
    VehicleTypeIn,
    VehicleTypeUpdate,
)

SETTING_FIELDS = (
    "name",
    "closing_day",
    "due_day",
    "reminder_day",
    "utility_bill_reminder_day",
    "collect_mode",
    "rounding",
    "refund_notice_days",
    "refund_min_stay_months",
    "move_out_cleaning_fee",
    "no_notice_penalty_percent",
    "justified_exit_fee",
    "utility_variance_mode",
    "bank_code",
    "bank_account_no",
    "bank_account_name",
    "electricity_max_unit_price",
)


def household_out(h: Household) -> HouseholdOut:
    data = {f: getattr(h, f) for f in HouseholdOut.model_fields if f != "setup_completed"}
    return HouseholdOut(**data, setup_completed=h.setup_completed_at is not None)


class HouseholdsService:
    def __init__(self, repo: HouseholdsRepository):
        self.repo = repo

    # --- cài đặt hộ / chu kỳ (FR-SET-07) ---
    def _household(self, hid: int) -> Household:
        household = self.repo.get_household(hid)
        if household is None:
            raise not_found()
        return household

    def get_settings(self, hid: int) -> HouseholdOut:
        return household_out(self._household(hid))

    def update_settings(self, hid: int, user_id: int, data: HouseholdUpdate) -> HouseholdOut:
        household = self._household(hid)
        changes = data.model_dump(exclude_unset=True)
        before = {k: getattr(household, k) for k in changes}
        for key, value in changes.items():
            setattr(household, key, value)
        self.repo.add_audit_log(hid, user_id, "update_settings", "households", hid, before=before, after=changes)
        self.repo.commit()
        return household_out(household)

    def complete_setup(self, hid: int, user_id: int) -> HouseholdOut:
        """Kết thúc trình thiết lập: cần có ít nhất một phòng (FR-SET-01)."""
        household = self._household(hid)
        if not self.repo.list_rooms(hid):
            raise AppError(400, "Cần có ít nhất một phòng trước khi hoàn tất thiết lập")
        household.setup_completed_at = datetime.now(UTC)
        self.repo.add_audit_log(hid, user_id, "complete_setup", "households", hid)
        self.repo.commit()
        return household_out(household)

    # --- cấu trúc nhà (FR-SET-02) ---
    def get_structure(self, hid: int) -> StructureOut:
        return StructureOut.model_validate(
            {
                "buildings": self.repo.list_buildings(hid),
                "floors": self.repo.list_floors(hid),
                "rooms": self.repo.list_rooms(hid),
            },
            from_attributes=True,
        )

    def bulk_structure(self, hid: int, user_id: int, data: StructureBulkIn) -> StructureOut:
        codes = [r.code.strip() for b in data.buildings for f in b.floors for r in f.rooms]
        if len(set(codes)) != len(codes):
            raise AppError(400, "Có mã phòng bị trùng trong danh sách")
        taken = [c for c in codes if self.repo.room_code_taken(hid, c)]
        if taken:
            raise AppError(409, f"Mã phòng đã tồn tại: {', '.join(taken)}")
        for b in data.buildings:
            building = self._new_building(hid, b.name.strip()) if b.name else None
            for f in b.floors:
                floor = self._new_floor(hid, f.name.strip(), building.id if building else None) if f.name else None
                for r in f.rooms:
                    self.repo.add_room(
                        hid, r.code.strip(), r.type, building.id if building else None, floor.id if floor else None
                    )
        self.repo.add_audit_log(hid, user_id, "bulk_structure", "rooms", None, after={"rooms": len(codes)})
        self.repo.commit()
        return self.get_structure(hid)

    def _new_building(self, hid: int, name: str) -> Building:
        if any(b.name == name for b in self.repo.list_buildings(hid)):
            raise AppError(409, f"Dãy '{name}' đã tồn tại")
        return self.repo.add_building(hid, name)

    def _new_floor(self, hid: int, name: str, building_id: int | None) -> Floor:
        if any(f.name == name and f.building_id == building_id for f in self.repo.list_floors(hid)):
            raise AppError(409, f"Lầu '{name}' đã tồn tại")
        return self.repo.add_floor(hid, name, building_id)

    def create_building(self, hid: int, data: BuildingIn) -> Building:
        building = self._new_building(hid, data.name)
        self.repo.commit()
        return building

    def rename_building(self, hid: int, building_id: int, data: BuildingIn) -> Building:
        building = self.repo.get_building(hid, building_id)
        if building is None:
            raise not_found()
        if any(b.name == data.name and b.id != building_id for b in self.repo.list_buildings(hid)):
            raise AppError(409, f"Dãy '{data.name}' đã tồn tại")
        building.name = data.name
        self.repo.commit()
        return building

    def delete_building(self, hid: int, building_id: int) -> None:
        building = self.repo.get_building(hid, building_id)
        if building is None:
            raise not_found()
        if self.repo.count_children_of_building(hid, building_id):
            raise AppError(409, "Dãy còn lầu hoặc phòng, hãy chuyển hoặc xóa chúng trước")
        self.repo.db.delete(building)
        self.repo.commit()

    def create_floor(self, hid: int, data: FloorIn) -> Floor:
        if data.building_id is not None and self.repo.get_building(hid, data.building_id) is None:
            raise not_found("Không tìm thấy dãy")
        floor = self._new_floor(hid, data.name.strip(), data.building_id)
        self.repo.commit()
        return floor

    def update_floor(self, hid: int, floor_id: int, data: FloorUpdate) -> Floor:
        floor = self.repo.get_floor(hid, floor_id)
        if floor is None:
            raise not_found()
        changes = data.model_dump(exclude_unset=True)
        if changes.get("name") is not None:
            name = changes["name"].strip()
            if any(
                f.name == name and f.building_id == floor.building_id and f.id != floor_id
                for f in self.repo.list_floors(hid)
            ):
                raise AppError(409, f"Lầu '{name}' đã tồn tại")
            floor.name = name
        if changes.get("sort_order") is not None:
            floor.sort_order = changes["sort_order"]
        self.repo.commit()
        return floor

    def delete_floor(self, hid: int, floor_id: int) -> None:
        floor = self.repo.get_floor(hid, floor_id)
        if floor is None:
            raise not_found()
        if self.repo.count_rooms_of_floor(hid, floor_id):
            raise AppError(409, "Lầu còn phòng, hãy chuyển hoặc xóa phòng trước")
        self.repo.db.delete(floor)
        self.repo.commit()

    # --- phòng (FR-SET-02, FR-SET-09) ---
    def _placement(self, hid: int, building_id: int | None, floor_id: int | None) -> tuple[int | None, int | None]:
        """Kiểm tra dãy/lầu thuộc hộ; lầu thuộc dãy nào thì phòng thuộc dãy đó."""
        if floor_id is not None:
            floor = self.repo.get_floor(hid, floor_id)
            if floor is None:
                raise not_found("Không tìm thấy lầu")
            if building_id is not None and floor.building_id != building_id:
                raise AppError(400, "Lầu không thuộc dãy đã chọn")
            return floor.building_id, floor_id
        if building_id is not None and self.repo.get_building(hid, building_id) is None:
            raise not_found("Không tìm thấy dãy")
        return building_id, None

    def create_room(self, hid: int, data: RoomIn) -> Room:
        code = data.code.strip()
        if self.repo.room_code_taken(hid, code):
            raise AppError(409, f"Mã phòng '{code}' đã tồn tại")
        building_id, floor_id = self._placement(hid, data.building_id, data.floor_id)
        room = self.repo.add_room(hid, code, data.type, building_id, floor_id)
        if data.category_id is not None:
            room.category_id = self._category(hid, data.category_id).id
        self.repo.commit()
        return room

    def update_room(self, hid: int, user_id: int, room_id: int, data: RoomUpdate) -> Room:
        room = self.repo.get_room(hid, room_id)
        if room is None:
            raise not_found()
        changes = data.model_dump(exclude_unset=True)
        before = {"code": room.code, "type": room.type}
        if "code" in changes and changes["code"] is not None:
            code = changes["code"].strip()
            if self.repo.room_code_taken(hid, code, except_id=room_id):
                raise AppError(409, f"Mã phòng '{code}' đã tồn tại")
            room.code = code
        if "floor_id" in changes or "building_id" in changes:
            floor_id = changes.get("floor_id", room.floor_id)
            if "building_id" in changes:
                building_id = changes["building_id"]
            else:
                building_id = None if floor_id is not None else room.building_id  # lầu quyết định dãy
            room.building_id, room.floor_id = self._placement(hid, building_id, floor_id)
        if changes.get("type") is not None:
            room.type = changes["type"]
        if changes.get("sort_order") is not None:
            room.sort_order = changes["sort_order"]
        if "category_id" in changes:
            cat_id = changes["category_id"]
            room.category_id = None if cat_id is None else self._category(hid, cat_id).id
        if before["type"] != room.type or before["code"] != room.code:
            self.repo.add_audit_log(
                hid,
                user_id,
                "update_room",
                "rooms",
                room.id,
                before=before,
                after={"code": room.code, "type": room.type},
            )
        self.repo.commit()
        return room

    def delete_room(self, hid: int, user_id: int, room_id: int) -> None:
        room = self.repo.get_room(hid, room_id)
        if room is None:
            raise not_found()
        self.repo.delete_room(hid, room)
        self.repo.add_audit_log(hid, user_id, "delete_room", "rooms", room_id, before={"code": room.code})
        self.repo.commit()

    # --- loại phòng (vd Phòng lớn tối đa 5 người, Phòng nhỏ 2 người) ---
    def _category(self, hid: int, cat_id: int) -> RoomCategory:
        cat = self.repo.get_room_category(hid, cat_id)
        if cat is None:
            raise AppError(422, "Loại phòng không tồn tại")
        return cat

    def list_room_categories(self, hid: int) -> list[RoomCategory]:
        return self.repo.list_room_categories(hid)

    def create_room_category(self, hid: int, user_id: int, data: RoomCategoryIn) -> RoomCategory:
        name = data.name.strip()
        if not name:
            raise AppError(422, "Tên loại phòng không được để trống")
        if self.repo.room_category_name_taken(hid, name):
            raise AppError(409, f"Loại phòng '{name}' đã có")
        cat = self.repo.add_room_category(
            hid, name=name, max_people=data.max_people, suggested_rent=data.suggested_rent
        )
        self.repo.add_audit_log(
            hid, user_id, "create_room_category", "room_categories", cat.id, after=data.model_dump()
        )
        self.repo.commit()
        return cat

    def update_room_category(self, hid: int, user_id: int, cat_id: int, data: RoomCategoryUpdate) -> RoomCategory:
        cat = self.repo.get_room_category(hid, cat_id)
        if cat is None:
            raise not_found()
        changes = data.model_dump(exclude_unset=True)
        for key in ("name", "sort_order"):
            if key in changes and changes[key] is None:
                changes.pop(key)
        if "name" in changes:
            changes["name"] = changes["name"].strip()
            if not changes["name"]:
                raise AppError(422, "Tên loại phòng không được để trống")
            if self.repo.room_category_name_taken(hid, changes["name"], except_id=cat_id):
                raise AppError(409, f"Loại phòng '{changes['name']}' đã có")
        before = {k: getattr(cat, k) for k in changes}
        for key, value in changes.items():
            setattr(cat, key, value)
        if changes:
            self.repo.add_audit_log(
                hid, user_id, "update_room_category", "room_categories", cat.id, before=before, after=changes
            )
        self.repo.commit()
        return cat

    def delete_room_category(self, hid: int, user_id: int, cat_id: int) -> None:
        cat = self.repo.get_room_category(hid, cat_id)
        if cat is None:
            raise not_found()
        if self.repo.room_category_in_use(hid, cat_id):
            raise AppError(409, "Còn phòng thuộc loại này; hãy đổi loại cho các phòng đó trước")
        self.repo.add_audit_log(
            hid, user_id, "delete_room_category", "room_categories", cat_id, before={"name": cat.name}
        )
        self.repo.delete_room_category(cat)
        self.repo.commit()

    # --- loại xe (FR-SET-06, BR-16) ---
    def list_vehicle_types(self, hid: int) -> list[VehicleType]:
        return self.repo.list_vehicle_types(hid)

    def create_vehicle_type(self, hid: int, user_id: int, data: VehicleTypeIn) -> VehicleType:
        name = data.name.strip()
        if self.repo.vehicle_name_taken(hid, name):
            raise AppError(409, f"Loại xe '{name}' đã tồn tại")
        vt = self.repo.add_vehicle_type(hid, name, data.monthly_price)
        self.repo.add_audit_log(
            hid,
            user_id,
            "create_vehicle_type",
            "vehicle_types",
            vt.id,
            after={"name": name, "monthly_price": data.monthly_price},
        )
        self.repo.commit()
        return vt

    def update_vehicle_type(self, hid: int, user_id: int, vt_id: int, data: VehicleTypeUpdate) -> VehicleType:
        vt = self.repo.get_vehicle_type(hid, vt_id)
        if vt is None:
            raise not_found()
        changes = data.model_dump(exclude_unset=True, exclude_none=True)
        if "name" in changes:
            changes["name"] = changes["name"].strip()
            if self.repo.vehicle_name_taken(hid, changes["name"], except_id=vt_id):
                raise AppError(409, f"Loại xe '{changes['name']}' đã tồn tại")
        before = {k: getattr(vt, k) for k in changes}
        for key, value in changes.items():
            setattr(vt, key, value)
        if "monthly_price" in changes:
            self.repo.add_audit_log(
                hid, user_id, "update_vehicle_price", "vehicle_types", vt.id, before=before, after=changes
            )
        self.repo.commit()
        return vt
