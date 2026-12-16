"""Bảng phí: khoản phí, giá 3 cấp, lịch sử giá, bật/tắt theo phòng.

Yêu cầu: FR-SET-03, 04, 08, BR-02, BR-17. Phụ trách: Tuấn.
"""

from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

CalcMethod = Literal["meter", "utility_bill_split", "per_person", "per_room", "per_vehicle", "fixed", "one_time"]
ScopeType = Literal["household", "building", "floor"]
MeterType = Literal["electric", "water"]

# Cách tính không có đơn giá riêng: theo hóa đơn điện lực (BR-14) và theo xe (giá ở loại xe, BR-16).
NO_PRICE_METHODS = ("utility_bill_split", "per_vehicle")


class FeeTemplateIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    calc_method: CalcMethod
    meter_type: MeterType | None = None
    is_rent: bool = False
    prorate: bool = False
    scope_type: ScopeType = "household"
    building_id: int | None = None
    floor_id: int | None = None
    unit_price: int | None = Field(default=None, ge=0)  # giá chung của hộ, tùy chọn
    effective_from: date | None = None  # mặc định: tháng hiện tại

    @model_validator(mode="after")
    def _consistent(self):
        needs_meter = self.calc_method in ("meter", "utility_bill_split")
        if needs_meter and self.meter_type is None:
            raise ValueError("Khoản theo chỉ số hoặc hóa đơn điện lực cần chọn điện hay nước")
        if not needs_meter and self.meter_type is not None:
            raise ValueError("Chỉ khoản theo chỉ số hoặc hóa đơn điện lực mới có loại đồng hồ")
        if self.calc_method == "utility_bill_split" and self.meter_type != "electric":
            raise ValueError("Chia theo hóa đơn điện lực chỉ dùng cho điện")
        if self.is_rent and self.calc_method != "per_room":
            raise ValueError("Tiền phòng phải tính theo phòng")
        if self.calc_method in NO_PRICE_METHODS and self.unit_price is not None:
            raise ValueError("Cách tính này không có đơn giá riêng")
        if self.scope_type == "household" and (self.building_id or self.floor_id):
            raise ValueError("Phạm vi cả nhà không gắn dãy hoặc lầu")
        if self.scope_type == "building" and (self.building_id is None or self.floor_id is not None):
            raise ValueError("Chọn đúng một dãy áp dụng")
        if self.scope_type == "floor" and (self.floor_id is None or self.building_id is not None):
            raise ValueError("Chọn đúng một lầu áp dụng")
        return self


class FeeTemplateUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    prorate: bool | None = None
    sort_order: int | None = None
    active: bool | None = None


class FeeTemplateOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    calc_method: CalcMethod
    meter_type: MeterType | None
    is_rent: bool
    prorate: bool
    scope_type: ScopeType
    building_id: int | None
    floor_id: int | None
    sort_order: int
    active: bool
    current_unit_price: int | None = None  # giá chung của hộ ở kỳ hiện tại


class PriceIn(BaseModel):
    """Đặt giá từ một kỳ. Không chọn đích = giá chung của hộ; room_ids / floor_id / building_id = giá riêng (BR-02)."""

    unit_price: int = Field(ge=0)
    effective_from: date
    room_ids: list[int] = Field(default_factory=list)
    floor_id: int | None = None
    building_id: int | None = None

    @model_validator(mode="after")
    def _one_kind_of_target(self):
        kinds = sum([bool(self.room_ids), self.floor_id is not None, self.building_id is not None])
        if kinds > 1:
            raise ValueError("Chỉ chọn một loại đích: phòng, lầu hoặc dãy")
        return self


class PriceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    fee_template_id: int
    building_id: int | None
    floor_id: int | None
    room_id: int | None
    unit_price: int
    effective_from: date


class ResolvedPriceOut(BaseModel):
    room_id: int
    applies: bool
    unit_price: int | None
    level: Literal["room", "floor", "building", "household"] | None


class RoomFeeIn(BaseModel):
    enabled: bool | None  # null: bỏ ghi đè, theo phạm vi của khoản phí


class CopyFromRoomIn(BaseModel):
    source_room_id: int
    target_room_ids: list[int] = Field(min_length=1)
