"""Thiết lập nhà: cài đặt hộ, dãy, lầu, phòng, loại xe.

Yêu cầu: FR-SET-01, 02, 06, 07, 09, BR-19. Phụ trách: Tuấn.
Quyền do dependency ở router kiểm tra; ở đây household_id luôn là của người gọi.
"""

from datetime import UTC, date, datetime

from app.core.clock import today_vn
from app.core.errors import AppError, not_found
from app.models import Building, Floor, Household, Room, RoomCategory, VehicleType
from app.repositories.households_repository import HouseholdsRepository
from app.schemas.households import (
    BuildingIn,
    FloorIn,
    FloorUpdate,
    HouseholdOut,
    HouseholdUpdate,
    HouseRegistrationIn,
    HouseRegistrationOut,
    RoomCategoryIn,
    RoomCategoryUpdate,
    RoomIn,
    RoomUpdate,
    StructureBulkIn,
    StructureOut,
    VehicleTypeIn,
    VehicleTypeUpdate,
)
from app.services import dia_gioi

SETTING_FIELDS = (
    "name",
    "closing_day",
    "due_days",
    "reminder_day",
    "utility_bill_reminder_day",
    "prepaid_refund_mode",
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


OPEN_HOUSE_KINDS = ("multi_floor", "row_house")  # nguyên căn, chung cư mini: làm sau
REGISTRATION_FIELDS = ("house_kind", "address_line", "province_code", "ward_code")


def _first_of_next_month(day: date) -> date:
    return date(day.year + (day.month == 12), day.month % 12 + 1, 1)


def household_out(h: Household) -> HouseholdOut:
    data = {f: getattr(h, f) for f in HouseholdOut.model_fields if f != "setup_completed"}
    return HouseholdOut(**data, setup_completed=h.setup_completed_at is not None)


class HouseholdsService:
    def __init__(self, repo: HouseholdsRepository):
        self.repo = repo

    # --- cài đặt hộ / chu kỳ (FR-SET-07) ---
    def _household(self, hid: int, for_update: bool = False) -> Household:
        household = self.repo.get_household_for_update(hid) if for_update else self.repo.get_household(hid)
        if household is None:
            raise not_found()
        return household

    def get_settings(self, hid: int) -> HouseholdOut:
        return household_out(self._household(hid))

    def update_settings(self, hid: int, user_id: int, data: HouseholdUpdate, today: date | None = None) -> HouseholdOut:
        changes = data.model_dump(exclude_unset=True)
        household = self._household(hid, for_update="closing_day" in changes)
        if "closing_day" in changes:
            self._change_closing_day(hid, user_id, household, changes.pop("closing_day"), today or today_vn())
        before = {k: getattr(household, k) for k in changes}
        for key, value in changes.items():
            setattr(household, key, value)
        if changes:
            self.repo.add_audit_log(hid, user_id, "update_settings", "households", hid, before=before, after=changes)
        self.repo.commit()
        return household_out(household)

    # --- đổi ngày chốt (BR-27) ---
    def _change_closing_day(self, hid: int, user_id: int, household: Household, new: int | None, today: date) -> None:
        """Chưa gửi hóa đơn nào của tháng này thì đổi ngay. Đã gửi thì ghi đề nghị, chủ xác nhận từ kỳ sau.

        Giả định bản 1.1: kỳ tiền là tháng lịch (billing_periods), nên "kỳ này" là tháng của hôm nay theo giờ Việt Nam.
        """
        old = household.closing_day
        if new == old:
            if household.pending_closing_day is not None:
                self.repo.add_audit_log(
                    hid,
                    user_id,
                    "cancel_closing_day",
                    "households",
                    hid,
                    before={"pending_closing_day": household.pending_closing_day},
                    after={"closing_day": old},
                )
            household.pending_closing_day = household.pending_closing_from = None
            return
        if old is not None and new is not None and self.repo.has_sent_invoice_in_month(hid, today.year, today.month):
            household.pending_closing_day = new
            household.pending_closing_from = _first_of_next_month(today)
            self.repo.add_audit_log(
                hid,
                user_id,
                "request_closing_day",
                "households",
                hid,
                before={"closing_day": old},
                after={"pending_closing_day": new, "pending_closing_from": household.pending_closing_from.isoformat()},
            )
            return
        household.closing_day = new
        household.pending_closing_day = household.pending_closing_from = None
        self.repo.add_audit_log(
            hid,
            user_id,
            "update_settings",
            "households",
            hid,
            before={"closing_day": old},
            after={"closing_day": new},
        )

    def confirm_closing_day(self, hid: int, user_id: int, today: date | None = None) -> HouseholdOut:
        """Chủ nhà xác nhận ngày chốt mới, từ đầu kỳ áp dụng và khi kỳ đó chưa gửi hóa đơn nào."""
        today = today or today_vn()
        household = self._household(hid, for_update=True)
        if household.pending_closing_day is None:
            raise AppError(409, "Không có đề nghị đổi ngày chốt nào đang chờ")
        start = household.pending_closing_from
        if today < start:
            raise AppError(409, f"Chưa đến kỳ áp dụng, xác nhận được từ {start.strftime('%d/%m/%Y')}")
        if self.repo.has_sent_invoice_in_month(hid, today.year, today.month):
            raise AppError(409, "Kỳ này đã gửi hóa đơn, hãy xác nhận từ đầu kỳ sau")
        old, new = household.closing_day, household.pending_closing_day
        household.closing_day = new
        household.pending_closing_day = household.pending_closing_from = None
        self.repo.add_audit_log(
            hid,
            user_id,
            "confirm_closing_day",
            "households",
            hid,
            before={"closing_day": old},
            after={"closing_day": new},
        )
        self.repo.commit()
        return household_out(household)

    def cancel_closing_day(self, hid: int, user_id: int) -> HouseholdOut:
        """Giữ ngày chốt cũ, bỏ đề nghị đang chờ."""
        household = self._household(hid, for_update=True)
        if household.pending_closing_day is None:
            raise AppError(409, "Không có đề nghị đổi ngày chốt nào đang chờ")
        before = {"pending_closing_day": household.pending_closing_day}
        household.pending_closing_day = household.pending_closing_from = None
        self.repo.add_audit_log(
            hid,
            user_id,
            "cancel_closing_day",
            "households",
            hid,
            before=before,
            after={"closing_day": household.closing_day},
        )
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

    # --- đăng ký nhà (F02, 16/12/2026): kiểu nhà + địa chỉ nhà cho thuê ---
    def register_house(self, hid: int, user_id: int, data: HouseRegistrationIn) -> HouseRegistrationOut:
        if data.house_kind is not None and data.house_kind not in OPEN_HOUSE_KINDS:
            raise AppError(422, "Kiểu nhà này sắp có, hiện chỉ đăng ký được nhà nhiều lầu hoặc dãy trọ")
        names = dia_gioi.lookup(data.province_code, data.ward_code)
        if names is None:
            raise AppError(422, "Tỉnh/thành hoặc phường/xã không có trong danh mục")
        household = self._household(hid)
        kind = data.house_kind or household.house_kind
        if household.house_kind and household.house_kind != kind and self.repo.list_rooms(hid):
            raise AppError(409, "Nhà đã có phòng; muốn đổi kiểu nhà hãy sửa lầu, dãy trong Thiết lập nhà")
        key = dia_gioi.address_key(data.address_line, data.province_code, data.ward_code)
        self.repo.lock_user(user_id)
        others = self.repo.owned_households(user_id, hid)
        if any(h.address_key == key for h in others):
            raise AppError(409, "Anh/chị đã đăng ký nhà ở địa chỉ này")
        warnings = []
        if any(h.name.strip().casefold() == household.name.strip().casefold() for h in others):
            warnings.append("Tên nhà này đã dùng cho nhà khác của bạn, nên đặt tên khác để dễ phân biệt")
        before = {f: getattr(household, f) for f in REGISTRATION_FIELDS}
        household.house_kind = kind
        household.address_line = data.address_line
        household.province_code, household.province_name = data.province_code, names[0]
        household.ward_code, household.ward_name = data.ward_code, names[1]
        household.address_key = key
        after = {f: getattr(household, f) for f in REGISTRATION_FIELDS}
        if self.repo.other_owner_has_address(user_id, key):
            after["duplicate_address_other_owner"] = True  # trang quản trị lọc theo cờ này
        self.repo.add_audit_log(hid, user_id, "register_house", "households", hid, before=before, after=after)
        self.repo.commit()
        return HouseRegistrationOut(household=household_out(household), warnings=warnings)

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
                    if r.category_id is not None:
                        self._category(hid, r.category_id)
                    self.repo.add_room(
                        hid,
                        r.code.strip(),
                        r.type,
                        building.id if building else None,
                        floor.id if floor else None,
                        r.category_id,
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
