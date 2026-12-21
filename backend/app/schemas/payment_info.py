"""Thông tin thanh toán của hóa đơn: mã chuyển khoản, VietQR và trang xem công khai (F08, FR-ROOM-05, BR-05, BR-30)."""

from typing import Literal

from pydantic import BaseModel

QrMissing = Literal["no_bank", "no_amount", "not_sent", "no_code"]


class BankAccountOut(BaseModel):
    bank_name: str
    account_no: str
    account_name: str | None


class PaymentInfoOut(BaseModel):
    transfer_code: str | None
    amount_due: int
    bank: BankAccountOut | None
    qr_svg: str | None
    # Vì sao không có QR: chưa cài ngân hàng hợp lệ, không còn số phải đóng, hoặc hóa đơn chưa gửi.
    qr_missing: QrMissing | None
    public_path: str | None  # /hoa-don/<token>, ghép với địa chỉ trang để gửi người thuê


class PublicLineOut(BaseModel):
    label: str
    quantity: int
    unit_price: int
    days: int | None
    period_days: int | None
    amount: int
    detail: dict | None  # chỉ số cũ, mới, số dùng của điện nước; không có mã nội bộ


class PublicInvoiceOut(BaseModel):
    room_code: str
    tenant_name: str
    kind: str
    status: str
    display_status: str
    due_date: str | None
    lines: list[PublicLineOut]
    rounding_adjustment: int
    total: int
    paid_amount: int
    amount_due: int
    transfer_code: str | None
    bank: BankAccountOut | None
    qr_svg: str | None
    qr_missing: QrMissing | None


class BankOut(BaseModel):
    code: str
    name: str
