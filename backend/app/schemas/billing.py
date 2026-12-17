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


class UtilityVarianceOut(BaseModel):
    """BR-21: chênh lệch = tiền hóa đơn điện lực chung − tổng tiền điện thu từ hóa đơn phòng của kỳ."""

    bill_total: int
    collected_from_rooms: int
    variance: int


class InvoiceLineOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    fee_template_id: int | None
    label: str
    quantity: int
    unit_price: int
    days: int | None
    period_days: int | None
    amount: int
    meta: dict | None


class InvoiceOut(BaseModel):
    id: int
    period_id: int
    room_id: int
    room_code: str
    tenancy_id: int
    tenant_name: str
    kind: str
    adjusts_invoice_id: int | None
    status: str
    display_status: str  # như status, thêm "overdue" khi quá hạn mà chưa trả đủ (BR-04)
    subtotal: int
    rounding_adjustment: int
    total: int
    paid_amount: int
    due_date: date | None
    sent_at: str | None
    warnings: list[str]
    note: str | None
    lines: list[InvoiceLineOut]


class SkippedRoom(BaseModel):
    room_id: int
    room_code: str
    reason: str


class GenerateResult(BaseModel):
    invoices: list[InvoiceOut]
    skipped: list[SkippedRoom]


class SendAllResult(BaseModel):
    sent: list[InvoiceOut]
    not_ready: list[InvoiceOut]


class AdjustmentIn(BaseModel):
    """Bản điều chỉnh của hóa đơn đã gửi (BR-03): số tiền âm là giảm, dương là thu thêm."""

    label: str = Field(min_length=1, max_length=200)
    amount: int = Field(ge=-(10**10), le=10**10)
    note: str = Field(min_length=1, max_length=1000)


class MoveOutReadingIn(BaseModel):
    meter_id: int
    reading: int = Field(ge=0, le=READING_MAX)


class MoveInReadingsIn(BaseModel):
    """Chỉ số điện nước lúc nhận phòng (đồng hồ riêng của phòng), ghi theo ngày vào ở."""

    readings: list[MoveOutReadingIn] = Field(min_length=1, max_length=20)


class SendRentOnlyIn(BaseModel):
    reason: str | None = Field(default=None, max_length=500)


class FinalInvoiceIn(BaseModel):
    """Hóa đơn cuối kỳ: ngày trả phòng và chỉ số điện nước ghi đúng ngày đó (đồng hồ riêng của phòng)."""

    end_date: date
    readings: list[MoveOutReadingIn] = Field(default_factory=list, max_length=20)
    cleaning_waived: bool = False  # trả phòng sạch như ban đầu: miễn phí vệ sinh
