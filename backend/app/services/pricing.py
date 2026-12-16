"""Phân giải đơn giá theo 3 cấp và lịch sử giá, THUẦN (không truy cập DB). BR-02, BR-17.

Cấp hẹp hơn ghi đè cấp rộng hơn: phòng > lầu > dãy > chung của hộ. Trong một cấp, lấy bản ghi mới nhất
có effective_from <= kỳ đang tính; đổi giá từ kỳ sau thì kỳ trước vẫn ra giá cũ.
"""

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class PriceRow:
    unit_price: int
    effective_from: date
    building_id: int | None = None
    floor_id: int | None = None
    room_id: int | None = None


@dataclass(frozen=True)
class RoomRef:
    id: int
    building_id: int | None
    floor_id: int | None
    type: str = "rental"


@dataclass(frozen=True)
class FeeScope:
    scope_type: str  # household | building | floor
    building_id: int | None = None
    floor_id: int | None = None


def first_of_month(day: date) -> date:
    return day.replace(day=1)


def resolve_with_level(rows: Iterable[PriceRow], room: RoomRef, period: date) -> tuple[int | None, str | None]:
    """(đơn giá, cấp áp dụng) cho phòng ở kỳ `period`; (None, None) nếu chưa có giá nào có hiệu lực.

    Cấp là một trong: room, floor, building, household.
    """
    period = first_of_month(period)
    effective = [r for r in rows if r.effective_from <= period]
    levels = (
        ("room", lambda r: r.room_id == room.id),
        ("floor", lambda r: r.floor_id is not None and r.floor_id == room.floor_id),
        ("building", lambda r: r.building_id is not None and r.building_id == room.building_id),
        ("household", lambda r: r.room_id is None and r.floor_id is None and r.building_id is None),
    )
    for level, matches in levels:
        found = [r for r in effective if matches(r)]
        if found:
            return max(found, key=lambda r: r.effective_from).unit_price, level
    return None, None


def resolve_unit_price(rows: Iterable[PriceRow], room: RoomRef, period: date) -> int | None:
    """Đơn giá áp dụng cho phòng ở kỳ `period`; None nếu chưa khai báo giá nào có hiệu lực."""
    return resolve_with_level(rows, room, period)[0]


def fee_applies(scope: FeeScope, room: RoomRef, room_override: bool | None) -> bool:
    """Khoản phí có áp cho phòng không: bật/tắt riêng của phòng (room_fees) thắng phạm vi của khoản phí."""
    if room_override is not None:
        return room_override
    if scope.scope_type == "household":
        return True
    if scope.scope_type == "building":
        return room.building_id == scope.building_id
    return room.floor_id == scope.floor_id


def meter_fee_state(calc_method: str, pricing_mode: str | None) -> str:
    """Khoản phí theo đồng hồ có được dùng cho phòng không, theo cách tính giá của đồng hồ gắn với phòng (BR-09, BR-14).

    pricing_mode: 'fixed' | 'utility_bill' của đồng hồ cùng loại gắn với phòng; None nếu phòng chưa gắn đồng hồ.
    Trả 'use' (tính), 'skip' (đồng hồ dùng cách kia, bỏ qua để không tính trùng) hoặc 'no_meter' (thiếu đồng hồ).
    """
    if pricing_mode is None:
        return "no_meter"
    wanted = {"meter": "fixed", "utility_bill_split": "utility_bill"}[calc_method]
    return "use" if pricing_mode == wanted else "skip"
