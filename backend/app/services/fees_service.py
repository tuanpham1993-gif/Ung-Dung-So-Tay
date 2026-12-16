"""Bảng phí: khoản phí, giá 3 cấp, lịch sử giá, bật/tắt theo phòng.

Yêu cầu: FR-SET-03, 04, 08, BR-02, BR-17. Phụ trách: Tuấn.
"""

from datetime import date

from app.core.errors import AppError, not_found
from app.models import FeePriceHistory, FeeTemplate
from app.repositories.fees_repository import FeesRepository
from app.repositories.households_repository import HouseholdsRepository
from app.schemas.fees import (
    NO_PRICE_METHODS,
    CopyFromRoomIn,
    FeeTemplateIn,
    FeeTemplateOut,
    FeeTemplateUpdate,
    PriceIn,
    ResolvedPriceOut,
)
from app.services.pricing import FeeScope, PriceRow, RoomRef, fee_applies, first_of_month, resolve_with_level


def price_rows(rows: list[FeePriceHistory]) -> list[PriceRow]:
    return [PriceRow(r.unit_price, r.effective_from, r.building_id, r.floor_id, r.room_id) for r in rows]


def room_ref(room) -> RoomRef:
    return RoomRef(room.id, room.building_id, room.floor_id, room.type)


class FeesService:
    def __init__(self, fees: FeesRepository, houses: HouseholdsRepository):
        self.fees = fees
        self.houses = houses

    def _template(self, hid: int, template_id: int) -> FeeTemplate:
        template = self.fees.get_template(hid, template_id)
        if template is None:
            raise not_found("Không tìm thấy khoản phí")
        return template

    def _out(self, t: FeeTemplate, rows: list[FeePriceHistory], today: date) -> FeeTemplateOut:
        period = first_of_month(today)
        household_rows = [
            r
            for r in rows
            if r.fee_template_id == t.id
            and r.room_id is None
            and r.floor_id is None
            and r.building_id is None
            and r.effective_from <= period
        ]
        current = max(household_rows, key=lambda r: r.effective_from).unit_price if household_rows else None
        out = FeeTemplateOut.model_validate(t)
        out.current_unit_price = current
        return out

    def list_templates(self, hid: int, include_inactive: bool = False) -> list[FeeTemplateOut]:
        rows = self.fees.list_prices(hid)
        return [self._out(t, rows, date.today()) for t in self.fees.list_templates(hid, include_inactive)]

    def create_template(self, hid: int, user_id: int, data: FeeTemplateIn) -> FeeTemplateOut:
        name = data.name.strip()
        if self.fees.template_name_taken(hid, name):
            raise AppError(409, f"Khoản phí '{name}' đã tồn tại")
        if data.is_rent and self.fees.rent_template_exists(hid):
            raise AppError(409, "Hộ đã có khoản tiền phòng")
        if data.building_id is not None and self.houses.get_building(hid, data.building_id) is None:
            raise not_found("Không tìm thấy dãy")
        if data.floor_id is not None and self.houses.get_floor(hid, data.floor_id) is None:
            raise not_found("Không tìm thấy lầu")
        template = self.fees.add_template(
            hid,
            name=name,
            calc_method=data.calc_method,
            meter_type=data.meter_type,
            is_rent=data.is_rent,
            prorate=data.prorate,
            scope_type=data.scope_type,
            building_id=data.building_id,
            floor_id=data.floor_id,
        )
        if data.unit_price is not None:
            effective = first_of_month(data.effective_from or date.today())
            self.fees.upsert_price(hid, template.id, data.unit_price, effective)
        self.fees.add_audit_log(
            hid,
            user_id,
            "create_fee",
            "fee_templates",
            template.id,
            after={"name": name, "calc_method": data.calc_method, "unit_price": data.unit_price},
        )
        self.fees.commit()
        return self._out(template, self.fees.list_prices(hid, template.id), date.today())

    def update_template(self, hid: int, user_id: int, template_id: int, data: FeeTemplateUpdate) -> FeeTemplateOut:
        template = self._template(hid, template_id)
        changes = data.model_dump(exclude_unset=True, exclude_none=True)
        if "name" in changes:
            changes["name"] = changes["name"].strip()
            if self.fees.template_name_taken(hid, changes["name"], except_id=template_id):
                raise AppError(409, f"Khoản phí '{changes['name']}' đã tồn tại")
        before = {k: getattr(template, k) for k in changes}
        for key, value in changes.items():
            setattr(template, key, value)
        if changes:
            self.fees.add_audit_log(
                hid, user_id, "update_fee", "fee_templates", template.id, before=before, after=changes
            )
        self.fees.commit()
        return self._out(template, self.fees.list_prices(hid, template.id), date.today())

    # --- giá (FR-SET-04, FR-SET-08) ---
    def list_prices(self, hid: int, template_id: int) -> list[FeePriceHistory]:
        self._template(hid, template_id)
        return self.fees.list_prices(hid, template_id)

    def set_prices(self, hid: int, user_id: int, template_id: int, data: PriceIn) -> list[FeePriceHistory]:
        template = self._template(hid, template_id)
        if template.calc_method in NO_PRICE_METHODS:
            raise AppError(400, "Khoản phí này không có đơn giá riêng")
        effective = first_of_month(data.effective_from)
        targets: list[dict] = [{}]
        if data.room_ids:
            rooms = self.houses.rooms_by_ids(hid, data.room_ids)
            if len(rooms) != len(set(data.room_ids)):
                raise not_found("Không tìm thấy phòng")
            targets = [{"room_id": r.id} for r in rooms]
        elif data.floor_id is not None:
            if self.houses.get_floor(hid, data.floor_id) is None:
                raise not_found("Không tìm thấy lầu")
            targets = [{"floor_id": data.floor_id}]
        elif data.building_id is not None:
            if self.houses.get_building(hid, data.building_id) is None:
                raise not_found("Không tìm thấy dãy")
            targets = [{"building_id": data.building_id}]
        saved, changes = [], []
        for target in targets:
            row, old = self.fees.upsert_price(hid, template_id, data.unit_price, effective, **target)
            saved.append(row)
            changes.append({**target, "old": old})
        self.fees.add_audit_log(
            hid,
            user_id,
            "set_price",
            "fee_templates",
            template_id,
            before={"changes": changes},
            after={
                "unit_price": data.unit_price,
                "effective_from": effective.isoformat(),
                "targets": [t or "household" for t in targets],
            },
        )
        self.fees.commit()
        return saved

    def delete_price(self, hid: int, user_id: int, template_id: int, price_id: int) -> None:
        """Chỉ xóa giá riêng (phòng/lầu/dãy) hoặc giá chưa đến kỳ hiệu lực; lịch sử giá chung đã hiệu lực thì giữ."""
        self._template(hid, template_id)
        row = self.fees.get_price(hid, template_id, price_id)
        if row is None:
            raise not_found()
        is_override = row.room_id is not None or row.floor_id is not None or row.building_id is not None
        if not is_override and row.effective_from <= first_of_month(date.today()):
            raise AppError(409, "Không xóa lịch sử giá đã có hiệu lực, hãy đặt giá mới từ kỳ sau")
        self.fees.add_audit_log(
            hid,
            user_id,
            "delete_price",
            "fee_price_history",
            row.id,
            before={"unit_price": row.unit_price, "effective_from": row.effective_from.isoformat()},
        )
        self.fees.delete_price(row)
        self.fees.commit()

    def resolved_prices(self, hid: int, template_id: int, period: date) -> list[ResolvedPriceOut]:
        """Giá áp dụng cho từng phòng ở một kỳ, kèm cấp đang áp dụng (phòng/lầu/dãy/chung)."""
        template = self._template(hid, template_id)
        rows = price_rows(self.fees.list_prices(hid, template_id))
        overrides = {rf.room_id: rf.enabled for rf in self.fees.list_room_fees(hid, template_id)}
        scope = FeeScope(template.scope_type, template.building_id, template.floor_id)
        out = []
        for room in self.houses.list_rooms(hid):
            ref = room_ref(room)
            price, level = resolve_with_level(rows, ref, period)
            out.append(
                ResolvedPriceOut(
                    room_id=room.id,
                    applies=fee_applies(scope, ref, overrides.get(room.id)),
                    unit_price=price,
                    level=level,
                )
            )
        return out

    # --- bật/tắt theo phòng ---
    def set_room_fee(self, hid: int, user_id: int, template_id: int, room_id: int, enabled: bool | None) -> None:
        self._template(hid, template_id)
        if self.houses.get_room(hid, room_id) is None:
            raise not_found("Không tìm thấy phòng")
        self.fees.set_room_fee(hid, template_id, room_id, enabled)
        self.fees.add_audit_log(
            hid,
            user_id,
            "set_room_fee",
            "room_fees",
            room_id,
            after={"fee_template_id": template_id, "enabled": enabled},
        )
        self.fees.commit()

    def copy_from_room(self, hid: int, user_id: int, data: CopyFromRoomIn) -> int:
        """FR-SET-04: sao chép cài đặt phí (bật/tắt và giá riêng) từ một phòng sang các phòng khác."""
        if self.houses.get_room(hid, data.source_room_id) is None:
            raise not_found("Không tìm thấy phòng nguồn")
        targets = [i for i in set(data.target_room_ids) if i != data.source_room_id]
        if len(self.houses.rooms_by_ids(hid, targets)) != len(targets):
            raise not_found("Không tìm thấy phòng đích")
        source_prices = [p for p in self.fees.list_prices(hid) if p.room_id == data.source_room_id]
        source_flags = self.fees.list_room_fees(hid, room_id=data.source_room_id)
        for target in targets:
            for flag in source_flags:
                self.fees.set_room_fee(hid, flag.fee_template_id, target, flag.enabled)
            for p in source_prices:
                self.fees.upsert_price(hid, p.fee_template_id, p.unit_price, p.effective_from, room_id=target)
        self.fees.add_audit_log(
            hid, user_id, "copy_room_fees", "rooms", data.source_room_id, after={"targets": targets}
        )
        self.fees.commit()
        return len(targets)
