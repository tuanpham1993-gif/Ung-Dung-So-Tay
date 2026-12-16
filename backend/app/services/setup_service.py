"""Trình thiết lập 5 bước: mẫu có sẵn và xem trước hóa đơn mẫu.

Yêu cầu: FR-SET-01, BR-14, BR-15, BR-16, BR-18. Phụ trách: Tuấn.
Mẫu chỉ có tên và cách tính, KHÔNG có đơn giá: giá là dữ liệu của từng hộ.
Xem trước ở đủ tháng, không lưu gì; hóa đơn thật do module hóa đơn tạo.
"""

from datetime import date

from app.core.errors import not_found
from app.core.money import round_to_thousand
from app.repositories.fees_repository import FeesRepository
from app.repositories.households_repository import HouseholdsRepository
from app.repositories.meters_repository import MetersRepository
from app.schemas.setup import (
    FeePreset,
    HouseTypePreset,
    PresetsOut,
    PreviewIn,
    PreviewLine,
    PreviewOut,
)
from app.services.fees_service import price_rows, room_ref
from app.services.pricing import FeeScope, fee_applies, first_of_month, meter_fee_state, resolve_unit_price

HOUSE_TYPES = [
    HouseTypePreset(
        key="multi_floor",
        label="Nhà nhiều lầu",
        description="Nhà có nhiều lầu, mỗi lầu vài phòng",
        has_buildings=False,
        has_floors=True,
    ),
    HouseTypePreset(
        key="single_row",
        label="Dãy trọ một tầng",
        description="Một dãy phòng liền nhau, không chia lầu",
        has_buildings=False,
        has_floors=False,
    ),
    HouseTypePreset(
        key="multi_building",
        label="Khu trọ nhiều dãy",
        description="Nhiều dãy, mỗi dãy một tầng",
        has_buildings=True,
        has_floors=False,
    ),
    HouseTypePreset(
        key="multi_building_floors",
        label="Nhiều dãy, nhiều lầu",
        description="Nhiều dãy, mỗi dãy có nhiều lầu",
        has_buildings=True,
        has_floors=True,
    ),
]

FEE_PRESETS = [
    FeePreset(
        name="Tiền phòng",
        calc_method="per_room",
        is_rent=True,
        prorate=True,
        hint="Số tiền cố định mỗi phòng mỗi tháng; đặt giá riêng cho từng phòng nếu khác nhau",
    ),
    FeePreset(
        name="Điện",
        calc_method="utility_bill_split",
        meter_type="electric",
        hint="Khuyến nghị: chia theo hóa đơn điện lực của tháng",
    ),
    FeePreset(
        name="Điện (đơn giá cố định)",
        calc_method="meter",
        meter_type="electric",
        hint="Số điện × đơn giá bạn đặt; app cảnh báo nếu vượt mức tối đa",
    ),
    FeePreset(
        name="Nước (theo chỉ số)",
        calc_method="meter",
        meter_type="water",
        hint="Số khối × đơn giá, khi có đồng hồ nước",
    ),
    FeePreset(
        name="Nước (theo người)",
        calc_method="per_person",
        prorate=True,
        hint="Dùng khi không có đồng hồ nước: số người × đơn giá",
    ),
    FeePreset(name="Wifi", calc_method="per_room", prorate=True, hint="Cố định mỗi phòng"),
    FeePreset(name="Rác", calc_method="per_room", prorate=True, hint="Cố định mỗi phòng"),
    FeePreset(
        name="Giữ xe", calc_method="per_vehicle", prorate=True, hint="Tính theo từng loại xe và giá giữ xe của loại đó"
    ),
    FeePreset(name="Phí vệ sinh chung", calc_method="fixed", hint="Số tiền khoán, sửa được từng kỳ"),
    FeePreset(name="Phí dọn phòng", calc_method="one_time", hint="Chỉ thu một lần khi vào ở hoặc trả phòng"),
]

VEHICLE_PRESETS = ["Xe tay ga", "Xe số", "Xe đạp"]


def get_presets() -> PresetsOut:
    return PresetsOut(house_types=HOUSE_TYPES, fees=FEE_PRESETS, vehicle_types=VEHICLE_PRESETS)


class SetupService:
    def __init__(self, houses: HouseholdsRepository, fees: FeesRepository, meters: MetersRepository):
        self.houses = houses
        self.fees = fees
        self.meters = meters

    def _room_meter_modes(self, hid: int, room_id: int) -> dict[str, str]:
        """{loại đồng hồ: cách tính giá} của các đồng hồ đang dùng gắn với phòng."""
        meters = {m.id: m for m in self.meters.list_meters(hid)}
        return {
            meters[mr.meter_id].meter_type: meters[mr.meter_id].pricing_mode
            for mr in self.meters.list_meter_rooms(hid)
            if mr.room_id == room_id and mr.meter_id in meters
        }

    def preview_invoice(self, hid: int, data: PreviewIn) -> PreviewOut:
        room = self.houses.get_room(hid, data.room_id)
        if room is None:
            raise not_found("Không tìm thấy phòng")
        household = self.houses.get_household(hid)
        period = first_of_month(data.period or date.today())
        ref = room_ref(room)
        all_prices = self.fees.list_prices(hid)
        overrides = {(rf.fee_template_id, rf.room_id): rf.enabled for rf in self.fees.list_room_fees(hid)}
        vehicle_prices = {v.id: v for v in self.houses.list_vehicle_types(hid)}
        meter_modes = self._room_meter_modes(hid, room.id)
        lines: list[PreviewLine] = []
        for t in self.fees.list_templates(hid):
            if not fee_applies(FeeScope(t.scope_type, t.building_id, t.floor_id), ref, overrides.get((t.id, room.id))):
                continue
            rows = price_rows([p for p in all_prices if p.fee_template_id == t.id])
            price = resolve_unit_price(rows, ref, period)
            line = PreviewLine(
                fee_id=t.id,
                name=t.name,
                calc_method=t.calc_method,
                quantity=None,
                unit_price=price,
                amount=None,
                monthly=t.calc_method != "one_time",
            )
            if t.calc_method in ("meter", "utility_bill_split"):
                state = meter_fee_state(t.calc_method, meter_modes.get(t.meter_type))
                if state == "skip":
                    continue  # phòng dùng cách tính kia cho cùng loại đồng hồ: không tính trùng
                if state == "no_meter":
                    line.note = "Phòng chưa gắn đồng hồ"
                elif t.calc_method == "utility_bill_split":
                    line.note = "Tính khi bạn nhập hóa đơn điện lực của kỳ"
                elif price is None:
                    line.note = "Chưa đặt đơn giá"
                else:
                    qty = data.electric_units if t.meter_type == "electric" else data.water_units
                    line.quantity, line.amount = qty, qty * price
            elif t.calc_method == "per_vehicle":
                total = 0
                for vt_id, count in data.vehicles.items():
                    vt = vehicle_prices.get(vt_id)
                    if vt is None:
                        raise not_found("Không tìm thấy loại xe")
                    total += count * vt.monthly_price
                line.quantity, line.amount = sum(data.vehicles.values()), total
                line.note = None if data.vehicles else "Chưa chọn xe mẫu"
            elif price is None:
                line.note = "Chưa đặt đơn giá"
            else:
                qty = data.people if t.calc_method == "per_person" else 1
                line.quantity, line.amount = qty, qty * price
            lines.append(line)
        subtotal = sum(line.amount or 0 for line in lines if line.monthly)
        rounded = household.rounding == "thousand"
        return PreviewOut(
            room_id=room.id,
            period=period,
            lines=lines,
            subtotal=subtotal,
            total=round_to_thousand(subtotal) if rounded else subtotal,
            rounded=rounded,
            incomplete=any(line.amount is None and line.monthly for line in lines),
        )
