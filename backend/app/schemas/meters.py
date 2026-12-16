"""Đồng hồ điện nước: riêng, chung (chia đều / theo người / theo tỉ lệ), không có đồng hồ.

Yêu cầu: FR-SET-05, BR-09, BR-13, BR-14. Phụ trách: Tuấn.
"""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

MeterType = Literal["electric", "water"]
Kind = Literal["private", "shared"]
SplitMethod = Literal["equal", "by_people", "by_ratio"]
PricingMode = Literal["fixed", "utility_bill"]
RATIO_TOTAL = 10_000  # phần vạn


class MeterRoomIn(BaseModel):
    room_id: int
    ratio_bp: int | None = Field(default=None, gt=0, le=RATIO_TOTAL)


class MeterRoomOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    room_id: int
    ratio_bp: int | None


class MeterIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    meter_type: MeterType
    kind: Kind = "private"
    split_method: SplitMethod | None = None
    pricing_mode: PricingMode = "fixed"
    initial_reading: int = Field(default=0, ge=0)
    rooms: list[MeterRoomIn] = Field(default_factory=list)

    @model_validator(mode="after")
    def _consistent(self):
        if (self.kind == "shared") != (self.split_method is not None):
            raise ValueError("Đồng hồ chung cần chọn cách chia; đồng hồ riêng không có cách chia")
        if self.pricing_mode == "utility_bill" and self.meter_type != "electric":
            raise ValueError("Chia theo hóa đơn điện lực chỉ dùng cho điện")
        return self


class MeterUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    split_method: SplitMethod | None = None  # chỉ đồng hồ chung
    pricing_mode: PricingMode | None = None
    initial_reading: int | None = Field(default=None, ge=0)
    active: bool | None = None


class MeterOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    meter_type: MeterType
    kind: Kind
    split_method: SplitMethod | None
    pricing_mode: PricingMode
    initial_reading: int
    active: bool
    rooms: list[MeterRoomOut] = []
