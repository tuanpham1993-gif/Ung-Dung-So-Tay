"""Đồng hồ điện nước: riêng, chung (chia đều / theo người / theo tỉ lệ), không có đồng hồ.

Yêu cầu: FR-SET-05, BR-09, BR-13, BR-14. Phụ trách: Tuấn.
Phòng không gắn đồng hồ nào thì khoản đó tính theo người, theo phòng hoặc khoán (khai báo ở bảng phí).
"""

from app.core.errors import AppError, not_found
from app.models import Meter
from app.repositories.households_repository import HouseholdsRepository
from app.repositories.meters_repository import MetersRepository
from app.schemas.meters import RATIO_TOTAL, MeterIn, MeterOut, MeterRoomIn, MeterRoomOut, MeterUpdate


class MetersService:
    def __init__(self, meters: MetersRepository, houses: HouseholdsRepository):
        self.meters = meters
        self.houses = houses

    def _meter(self, hid: int, meter_id: int) -> Meter:
        meter = self.meters.get_meter(hid, meter_id)
        if meter is None:
            raise not_found("Không tìm thấy đồng hồ")
        return meter

    def _out(self, meter: Meter, rooms) -> MeterOut:
        out = MeterOut.model_validate(meter)
        out.rooms = [MeterRoomOut.model_validate(r) for r in rooms if r.meter_id == meter.id]
        return out

    def list_meters(self, hid: int, include_inactive: bool = False) -> list[MeterOut]:
        meters = self.meters.list_meters(hid, include_inactive)
        rooms = self.meters.list_meter_rooms(hid, [m.id for m in meters])
        return [self._out(m, rooms) for m in meters]

    def get_meter(self, hid: int, meter_id: int) -> MeterOut:
        meter = self._meter(hid, meter_id)
        return self._out(meter, self.meters.list_meter_rooms(hid, [meter.id]))

    def create_meter(self, hid: int, user_id: int, data: MeterIn) -> MeterOut:
        name = data.name.strip()
        if self.meters.name_taken(hid, name):
            raise AppError(409, f"Đồng hồ '{name}' đã tồn tại")
        meter = self.meters.add_meter(
            hid,
            name=name,
            meter_type=data.meter_type,
            kind=data.kind,
            split_method=data.split_method,
            pricing_mode=data.pricing_mode,
            initial_reading=data.initial_reading,
        )
        if data.rooms:
            self._set_rooms(hid, meter, data.rooms)
        self.meters.add_audit_log(
            hid,
            user_id,
            "create_meter",
            "meters",
            meter.id,
            after={"name": name, "meter_type": data.meter_type, "kind": data.kind},
        )
        self.meters.commit()
        return self.get_meter(hid, meter.id)

    def update_meter(self, hid: int, user_id: int, meter_id: int, data: MeterUpdate) -> MeterOut:
        meter = self._meter(hid, meter_id)
        changes = data.model_dump(exclude_unset=True, exclude_none=True)
        if "name" in changes:
            changes["name"] = changes["name"].strip()
            if self.meters.name_taken(hid, changes["name"], except_id=meter_id):
                raise AppError(409, f"Đồng hồ '{changes['name']}' đã tồn tại")
        if "split_method" in changes and meter.kind != "shared":
            raise AppError(400, "Chỉ đồng hồ chung mới có cách chia")
        if changes.get("pricing_mode") == "utility_bill" and meter.meter_type != "electric":
            raise AppError(400, "Chia theo hóa đơn điện lực chỉ dùng cho điện")
        before = {k: getattr(meter, k) for k in changes}
        for key, value in changes.items():
            setattr(meter, key, value)
        if "split_method" in changes:  # đổi cách chia thì tỉ lệ cũ không còn đúng
            self._validate_ratios(
                meter,
                [
                    MeterRoomIn(room_id=r.room_id, ratio_bp=r.ratio_bp)
                    for r in self.meters.list_meter_rooms(hid, [meter.id])
                ],
            )
        self.meters.add_audit_log(hid, user_id, "update_meter", "meters", meter.id, before=before, after=changes)
        self.meters.commit()
        return self.get_meter(hid, meter_id)

    def set_rooms(self, hid: int, user_id: int, meter_id: int, items: list[MeterRoomIn]) -> MeterOut:
        meter = self._meter(hid, meter_id)
        self._set_rooms(hid, meter, items)
        self.meters.add_audit_log(
            hid, user_id, "set_meter_rooms", "meters", meter.id, after={"rooms": [i.model_dump() for i in items]}
        )
        self.meters.commit()
        return self.get_meter(hid, meter_id)

    def _validate_ratios(self, meter: Meter, items: list[MeterRoomIn]) -> None:
        if meter.split_method == "by_ratio":
            if items and (any(i.ratio_bp is None for i in items) or sum(i.ratio_bp or 0 for i in items) != RATIO_TOTAL):
                raise AppError(400, "Tỉ lệ các phòng phải đủ 100%")
        elif any(i.ratio_bp is not None for i in items):
            raise AppError(400, "Chỉ chia theo tỉ lệ mới nhập tỉ lệ")

    def _set_rooms(self, hid: int, meter: Meter, items: list[MeterRoomIn]) -> None:
        room_ids = [i.room_id for i in items]
        if len(set(room_ids)) != len(room_ids):
            raise AppError(400, "Một phòng chỉ xuất hiện một lần trong đồng hồ")
        if meter.kind == "private" and len(items) > 1:
            raise AppError(400, "Đồng hồ riêng chỉ gắn một phòng")
        if len(self.houses.rooms_by_ids(hid, room_ids)) != len(room_ids):
            raise not_found("Không tìm thấy phòng")
        self._validate_ratios(meter, items)
        if meter.active:
            clash = self.meters.rooms_on_other_active_meters(hid, meter.meter_type, room_ids, meter.id)
            if clash:
                raise AppError(409, f"Phòng đã gắn với đồng hồ '{clash[0][1]}' cùng loại")
        self.meters.replace_rooms(hid, meter.id, [(i.room_id, i.ratio_bp) for i in items])
