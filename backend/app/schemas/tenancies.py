"""Lượt thuê: nhận người thuê vào ở, sửa thông tin, xe theo loại.

Yêu cầu: FR-ROOM-02, BR-08, BR-16. Phụ trách: Tuấn.
"""

from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class TenancyVehicleIn(BaseModel):
    vehicle_type_id: int
    plate: str | None = Field(default=None, max_length=20)


class TenancyVehicleOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    vehicle_type_id: int
    plate: str | None
    start_date: date


class TenancyIn(BaseModel):
    room_id: int
    display_name: str = Field(min_length=1, max_length=100)
    phone: str | None = Field(default=None, max_length=20)
    people_count: int = Field(default=1, ge=1, le=50)
    start_date: date
    deposit: int = Field(default=0, ge=0)
    vehicles: list[TenancyVehicleIn] = Field(default_factory=list, max_length=20)


class TenancyUpdate(BaseModel):
    display_name: str | None = Field(default=None, min_length=1, max_length=100)
    phone: str | None = Field(default=None, max_length=20)
    people_count: int | None = Field(default=None, ge=1, le=50)
    deposit: int | None = Field(default=None, ge=0)


class TenancyOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    room_id: int
    display_name: str
    phone: str | None
    people_count: int
    start_date: date
    notice_date: date | None
    end_date: date | None
    deposit: int
    refund_decision: str | None = None
    refund_waived: bool = False
    refund_note: str | None = None
    refund_amount: int | None = None
    damage_deduction: int = 0
    damage_note: str | None = None
    penalty_amount: int = 0
    vehicles: list[TenancyVehicleOut] = []


# --- trả phòng, hoàn cọc (FR-ROOM-09, BR-20, BR-22) ---
class MoveOutNoticeIn(BaseModel):
    notice_date: date


class RefundProposalOut(BaseModel):
    """Đề xuất của app; chủ nhà xác nhận hoặc du di (có lý do chính đáng) khi chốt trả phòng.

    outcome: full = hoàn cọc; late_notice = ở đủ tháng nhưng báo trước chưa đủ, trừ `penalty` rồi hoàn phần còn lại;
    forfeit = mất cọc. Du di (có lý do chính đáng) thì chỉ trừ `justified_fee` thay cho `penalty`.
    """

    eligible: bool
    outcome: Literal["full", "late_notice", "forfeit"]
    penalty: int
    justified_fee: int
    reasons: list[str]
    notice_date: date
    end_date: date
    notice_days: int
    months_stayed: int
    min_notice_days: int
    min_stay_months: int
    deposit: int


class MoveOutReadingIn(BaseModel):
    meter_id: int
    reading: int = Field(ge=0, le=10**12)


class MoveOutIn(BaseModel):
    end_date: date
    waived: bool = False  # chủ nhà du di: hoàn cọc dù chưa đủ điều kiện (BR-22)
    note: str | None = Field(default=None, max_length=1000)
    readings: list[MoveOutReadingIn] = Field(default_factory=list, max_length=20)  # chỉ số ngày trả phòng
    damage_deduction: int = Field(default=0, ge=0, le=10**10)  # khấu trừ hư hỏng (BR-06)
    damage_note: str | None = Field(default=None, max_length=1000)
    cleaning_waived: bool = False  # trả phòng sạch như ban đầu: miễn phí vệ sinh của hộ


class MoveOutResult(BaseModel):
    """Kết quả tất toán (BR-06, BR-20). refund_amount: số tiền trả lại người thuê; still_owed: người thuê còn nợ."""

    tenancy: "TenancyOut"
    final_invoice_id: int
    final_invoice_total: int
    deposit: int
    penalty_amount: int
    damage_deduction: int
    refund_amount: int
    still_owed: int


MoveOutResult.model_rebuild()
