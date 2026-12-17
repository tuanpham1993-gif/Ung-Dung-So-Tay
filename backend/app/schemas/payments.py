"""Thu tiền (F08, FR-ROOM-06) và trạng thái thu của kỳ (F07, FR-ROOM-01)."""

from datetime import date
from typing import Literal

from pydantic import BaseModel, Field, field_validator

from app.schemas.billing import InvoiceOut


class PaymentIn(BaseModel):
    """Một lần thu. Bỏ trống amount = thu hết số còn lại. idempotency_key: máy khách tự sinh, gửi lại khi mạng lỗi."""

    amount: int | None = Field(default=None, ge=-10_000_000_000, le=10_000_000_000)
    method: Literal["cash", "transfer"] = "cash"
    paid_on: date | None = None
    note: str | None = Field(default=None, max_length=500)
    idempotency_key: str | None = Field(default=None, min_length=8, max_length=64, pattern=r"^[A-Za-z0-9_-]+$")


class VoidIn(BaseModel):
    reason: str = Field(min_length=1, max_length=500)

    @field_validator("reason")
    @classmethod
    def _not_blank(cls, v: str) -> str:
        v = " ".join(v.split())
        if not v:
            raise ValueError("Hãy ghi lý do hủy")
        return v


class PaymentOut(BaseModel):
    id: int
    invoice_id: int
    amount: int
    method: str
    paid_on: date
    received_by_name: str
    note: str | None
    created_at: str
    voided: bool
    void_reason: str | None
    voided_by_name: str | None


class PaymentResult(BaseModel):
    payment: PaymentOut
    invoice: InvoiceOut


class CollectionInvoice(BaseModel):
    id: int
    kind: str
    status: str
    display_status: str
    total: int
    paid_amount: int
    remaining: int
    due_date: date | None


class CollectionTenant(BaseModel):
    tenancy_id: int
    tenant_name: str
    moved_out: bool
    status: str  # no_invoice, draft, waiting, partial, paid, overdue, refund
    billed: int
    paid: int
    owed: int
    invoices: list[CollectionInvoice]


class CollectionRoom(BaseModel):
    room_id: int
    room_code: str
    room_type: str  # rental, family, vacant, inactive
    tenants: list[CollectionTenant]


class CollectionGroup(BaseModel):
    name: str  # "Dãy A · Lầu 1", "Lầu 2" hoặc "Phòng" khi nhà không chia lầu
    rooms: list[CollectionRoom]


class CollectionOut(BaseModel):
    period_id: int
    start_date: date
    end_date: date
    billed: int  # phải thu
    paid: int  # đã thu
    owed: int  # còn nợ (âm: còn phải trả lại)
    groups: list[CollectionGroup]
