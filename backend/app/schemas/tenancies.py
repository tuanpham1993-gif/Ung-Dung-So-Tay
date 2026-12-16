"""Lượt thuê: nhận người thuê vào ở, sửa thông tin, xe theo loại.

Yêu cầu: FR-ROOM-02, BR-08, BR-16. Phụ trách: Tuấn.
"""

from datetime import date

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
    vehicles: list[TenancyVehicleOut] = []


# --- trả phòng, hoàn cọc (FR-ROOM-09, BR-20, BR-22) ---
class MoveOutNoticeIn(BaseModel):
    notice_date: date


class RefundProposalOut(BaseModel):
    """Đề xuất của app; chủ nhà xác nhận hoặc du di khi chốt trả phòng.

    Nợ hóa đơn cuối kỳ và số tiền hoàn cụ thể tính ở bước tất toán (làm cùng F07).
    """

    eligible: bool
    reasons: list[str]
    notice_date: date
    end_date: date
    notice_days: int
    months_stayed: int
    min_notice_days: int
    min_stay_months: int
    deposit: int


class MoveOutIn(BaseModel):
    end_date: date
    waived: bool = False  # chủ nhà du di: hoàn cọc dù chưa đủ điều kiện (BR-22)
    note: str | None = Field(default=None, max_length=1000)
