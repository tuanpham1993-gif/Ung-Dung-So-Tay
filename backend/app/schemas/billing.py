"""Kỳ, chỉ số, hóa đơn điện lực, tạo và gửi hóa đơn.

Yêu cầu: FR-ROOM-01, 03, 04, 11, BR-01, BR-03, BR-04, BR-08, BR-14, BR-15, BR-21. Phụ trách: Tuấn.
"""

from datetime import date

from pydantic import BaseModel, ConfigDict, Field

READING_MAX = 10**12  # chặn số vô lý gõ nhầm, vẫn vừa BIGINT


class PeriodOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    year: int
    month: int
    start_date: date
    end_date: date
    status: str


class MeterReadingIn(BaseModel):
    """Chỉ số cuối kỳ. Chỉ số cũ do máy chủ lấy từ kỳ trước, không nhận từ client.

    Thay đồng hồ (BR-01): gửi đủ replacement_reason, old_meter_end, new_meter_start.
    """

    reading: int = Field(ge=0, le=READING_MAX)
    read_on: date
    replacement_reason: str | None = Field(default=None, max_length=500)
    old_meter_end: int | None = Field(default=None, ge=0, le=READING_MAX)
    new_meter_start: int | None = Field(default=None, ge=0, le=READING_MAX)


class MeterReadingRow(BaseModel):
    """Một dòng trên màn nhập chỉ số: đồng hồ, chỉ số cũ, chỉ số mới (nếu đã nhập), số dùng."""

    meter_id: int
    meter_name: str
    meter_type: str
    kind: str
    pricing_mode: str
    previous_reading: int
    reading: int | None
    read_on: date | None
    replacement_reason: str | None
    old_meter_end: int | None
    new_meter_start: int | None
    usage: int | None


class UtilityBillIn(BaseModel):
    meter_id: int | None = None  # None: hóa đơn chung cả nhà
    total_amount: int = Field(ge=0, le=10**12)
    total_kwh: int = Field(gt=0, le=10**9)
    image_url: str | None = Field(default=None, max_length=500)


class UtilityBillOut(BaseModel):
    id: int
    meter_id: int | None
    total_amount: int
    total_kwh: int
    image_url: str | None
    average_unit_price: int  # BR-14, làm tròn về đồng để hiển thị
