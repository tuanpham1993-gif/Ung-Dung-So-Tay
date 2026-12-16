"""Trình thiết lập 5 bước: mẫu có sẵn và xem trước hóa đơn mẫu.

Yêu cầu: FR-SET-01. Phụ trách: Tuấn.
"""

from datetime import date

from pydantic import BaseModel, Field


class HouseTypePreset(BaseModel):
    key: str
    label: str
    description: str
    has_buildings: bool
    has_floors: bool


class FeePreset(BaseModel):
    name: str
    calc_method: str
    meter_type: str | None = None
    is_rent: bool = False
    prorate: bool = False
    hint: str


class PresetsOut(BaseModel):
    house_types: list[HouseTypePreset]
    fees: list[FeePreset]
    vehicle_types: list[str]  # chỉ tên; giá do hộ tự chốt (BR-16)


class PreviewIn(BaseModel):
    """Số liệu mẫu để xem trước; không lưu gì."""

    room_id: int
    period: date | None = None
    electric_units: int = Field(default=100, ge=0)
    water_units: int = Field(default=5, ge=0)
    people: int = Field(default=1, ge=0)
    vehicles: dict[int, int] = Field(default_factory=dict)  # vehicle_type_id -> số xe


class PreviewLine(BaseModel):
    fee_id: int
    name: str
    calc_method: str
    quantity: int | None
    unit_price: int | None
    amount: int | None  # None: chưa tính được
    note: str | None = None
    monthly: bool = True  # False: khoản thu một lần, không cộng vào tổng tháng


class PreviewOut(BaseModel):
    room_id: int
    period: date
    lines: list[PreviewLine]
    subtotal: int
    total: int  # sau làm tròn (nếu hộ bật)
    rounded: bool
    incomplete: bool  # còn khoản chưa tính được
