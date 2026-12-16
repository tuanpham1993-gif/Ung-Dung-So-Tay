"""Người thuê, lượt thuê, xe, trả phòng, hoàn cọc.

Yêu cầu: FR-ROOM-02, FR-ROOM-09, BR-06, BR-08, BR-16, BR-20, BR-22. Phụ trách: Tuấn.
Phần này: nhận người thuê vào ở và sửa thông tin/xe. Trả phòng và hoàn cọc làm ở đợt sau.
"""

from datetime import date

from app.core.errors import AppError, not_found
from app.models import Tenancy
from app.repositories.households_repository import HouseholdsRepository
from app.repositories.tenancies_repository import TenanciesRepository
from app.schemas.tenancies import TenancyIn, TenancyOut, TenancyUpdate, TenancyVehicleIn, TenancyVehicleOut


class TenanciesService:
    def __init__(self, tenancies: TenanciesRepository, houses: HouseholdsRepository):
        self.tenancies = tenancies
        self.houses = houses

    # --- điểm nối cho hóa đơn (Lợi) ---
    def get_active_tenancy(self, hid: int, room_id: int) -> Tenancy | None:
        return self.tenancies.get_active_by_room(hid, room_id)

    def get_tenancy_for_period(self, hid: int, room_id: int, period_start: date, period_end: date) -> Tenancy | None:
        return self.tenancies.get_for_period(hid, room_id, period_start, period_end)

    # --- đọc ---
    def _out(self, tenancy: Tenancy, vehicles) -> TenancyOut:
        out = TenancyOut.model_validate(tenancy)
        out.vehicles = [TenancyVehicleOut.model_validate(v) for v in vehicles if v.tenancy_id == tenancy.id]
        return out

    def _tenancy(self, hid: int, tenancy_id: int) -> Tenancy:
        tenancy = self.tenancies.get(hid, tenancy_id)
        if tenancy is None:
            raise not_found("Không tìm thấy lượt thuê")
        return tenancy

    def list_active(self, hid: int) -> list[TenancyOut]:
        items = self.tenancies.list_active(hid)
        vehicles = self.tenancies.list_vehicles(hid, [t.id for t in items])
        return [self._out(t, vehicles) for t in items]

    def get(self, hid: int, tenancy_id: int) -> TenancyOut:
        tenancy = self._tenancy(hid, tenancy_id)
        return self._out(tenancy, self.tenancies.list_vehicles(hid, [tenancy.id]))

    # --- vào ở ---
    def _check_vehicle_types(self, hid: int, items: list[TenancyVehicleIn]) -> None:
        wanted = {i.vehicle_type_id for i in items}
        found = {v.id: v for v in self.tenancies.vehicle_types_by_ids(hid, list(wanted))}
        if wanted - found.keys():
            raise not_found("Không tìm thấy loại xe")
        if any(not found[i].active for i in wanted):
            raise AppError(400, "Loại xe đã ngưng dùng, hãy chọn loại khác")

    def check_in(self, hid: int, user_id: int, data: TenancyIn) -> TenancyOut:
        room = self.houses.get_room(hid, data.room_id)
        if room is None:
            raise not_found("Không tìm thấy phòng")
        if room.type != "rental":  # BR-08: chỉ phòng cho thuê mới có lượt thuê
            raise AppError(400, "Chỉ phòng cho thuê mới nhận người thuê")
        if self.tenancies.get_active_by_room(hid, room.id) is not None:
            raise AppError(409, f"Phòng {room.code} đang có người ở")
        self._check_vehicle_types(hid, data.vehicles)
        tenancy = self.tenancies.add(
            hid,
            room_id=room.id,
            display_name=data.display_name.strip(),
            phone=(data.phone or "").strip() or None,
            people_count=data.people_count,
            start_date=data.start_date,
            deposit=data.deposit,
        )
        for v in data.vehicles:
            self.tenancies.add_vehicle(
                hid,
                tenancy_id=tenancy.id,
                vehicle_type_id=v.vehicle_type_id,
                plate=(v.plate or "").strip() or None,
                start_date=data.start_date,
            )
        self.tenancies.add_audit_log(
            hid,
            user_id,
            "check_in",
            "tenancies",
            tenancy.id,
            after={"room_id": room.id, "start_date": data.start_date.isoformat(), "deposit": data.deposit},
        )
        self.tenancies.commit()
        return self.get(hid, tenancy.id)

    # --- sửa ---
    def _require_open(self, tenancy: Tenancy) -> None:
        if tenancy.end_date is not None:
            raise AppError(400, "Lượt thuê này đã kết thúc")

    def update(self, hid: int, user_id: int, tenancy_id: int, data: TenancyUpdate) -> TenancyOut:
        tenancy = self._tenancy(hid, tenancy_id)
        self._require_open(tenancy)
        changes = data.model_dump(exclude_unset=True)
        if changes.get("display_name") is None:
            changes.pop("display_name", None)
        if changes.get("people_count") is None:
            changes.pop("people_count", None)
        if changes.get("deposit") is None:
            changes.pop("deposit", None)
        if "display_name" in changes:
            changes["display_name"] = changes["display_name"].strip()
        if "phone" in changes:
            changes["phone"] = (changes["phone"] or "").strip() or None
        before = {k: getattr(tenancy, k) for k in changes}
        for key, value in changes.items():
            setattr(tenancy, key, value)
        if changes:
            self.tenancies.add_audit_log(
                hid, user_id, "update_tenancy", "tenancies", tenancy.id, before=before, after=changes
            )
        self.tenancies.commit()
        return self.get(hid, tenancy.id)

    def add_vehicle(self, hid: int, user_id: int, tenancy_id: int, data: TenancyVehicleIn, today: date) -> TenancyOut:
        tenancy = self._tenancy(hid, tenancy_id)
        self._require_open(tenancy)
        self._check_vehicle_types(hid, [data])
        self.tenancies.add_vehicle(
            hid,
            tenancy_id=tenancy.id,
            vehicle_type_id=data.vehicle_type_id,
            plate=(data.plate or "").strip() or None,
            start_date=max(today, tenancy.start_date),
        )
        self.tenancies.add_audit_log(
            hid, user_id, "add_vehicle", "tenancies", tenancy.id, after={"vehicle_type_id": data.vehicle_type_id}
        )
        self.tenancies.commit()
        return self.get(hid, tenancy.id)

    def remove_vehicle(self, hid: int, user_id: int, tenancy_id: int, vehicle_id: int, today: date) -> TenancyOut:
        """Không xóa cứng: đặt ngày kết thúc để giữ lịch sử (hóa đơn kỳ trước vẫn đúng)."""
        tenancy = self._tenancy(hid, tenancy_id)
        self._require_open(tenancy)
        vehicle = self.tenancies.get_vehicle(hid, tenancy_id, vehicle_id)
        if vehicle is None:
            raise not_found("Không tìm thấy xe")
        vehicle.end_date = max(today, vehicle.start_date)
        self.tenancies.add_audit_log(
            hid, user_id, "remove_vehicle", "tenancies", tenancy.id, before={"vehicle_id": vehicle_id}
        )
        self.tenancies.commit()
        return self.get(hid, tenancy.id)
