"""Quy tắc thu tiền (F08, FR-ROOM-06) và trạng thái thu của kỳ (F07, FR-ROOM-01). Hàm thuần, không truy vấn DB.

Hóa đơn âm (trả lại tiền thu trước khi trả phòng, bản điều chỉnh giảm): "thu" là số âm, nghĩa là chủ nhà trả lại.
"""

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date


def paid_state(total: int, paid: int) -> str:
    """Trạng thái lưu của hóa đơn đã gửi theo số đã trả: sent, partially_paid hoặc paid."""
    if total == 0 or paid == total:
        return "paid"
    return "sent" if paid == 0 else "partially_paid"


def remaining(total: int, paid: int) -> int:
    return total - paid


def check_amount(total: int, paid: int, amount: int) -> str | None:
    """Lý do không ghi được lần thu này, hoặc None. Chặn thu quá số còn lại và sai dấu."""
    left = remaining(total, paid)
    if left == 0:
        return "Hóa đơn này đã thu đủ"
    if amount == 0:
        return "Số tiền phải khác 0"
    if (left > 0) != (amount > 0):
        return "Hóa đơn này là tiền trả lại cho người thuê" if left < 0 else "Số tiền phải lớn hơn 0"
    if abs(amount) > abs(left):
        return f"Số tiền lớn hơn số còn lại {format_vnd(abs(left))}"
    return None


def format_vnd(amount: int) -> str:
    return f"{amount:,}".replace(",", ".") + "đ"


@dataclass(frozen=True)
class InvoiceFigures:
    status: str  # draft, sent, partially_paid, paid
    total: int
    paid: int
    due_date: date | None


def is_overdue(inv: InvoiceFigures, today: date) -> bool:
    return (
        inv.status in ("sent", "partially_paid")
        and inv.due_date is not None
        and inv.due_date < today
        and remaining(inv.total, inv.paid) > 0
    )


@dataclass(frozen=True)
class TenancyFigures:
    status: str  # no_invoice, draft, waiting, partial, paid, overdue, refund
    billed: int  # phải thu: tổng các hóa đơn đã gửi
    paid: int
    owed: int  # còn lại; âm = chủ nhà còn phải trả lại


def tenancy_figures(invoices: Iterable[InvoiceFigures], today: date) -> TenancyFigures:
    """Gộp các hóa đơn của một người thuê trong kỳ (hóa đơn tháng, vào ở, trả phòng, điều chỉnh)."""
    invoices = list(invoices)
    sent = [i for i in invoices if i.status != "draft"]
    billed = sum(i.total for i in sent)
    paid = sum(i.paid for i in sent)
    owed = billed - paid
    if not invoices:
        status = "no_invoice"
    elif not sent:
        status = "draft"
    elif owed < 0:
        status = "refund"
    elif owed == 0:
        status = "paid" if not any(i.status == "draft" for i in invoices) else "draft"
    elif any(is_overdue(i, today) for i in sent):
        status = "overdue"
    elif paid != 0:
        status = "partial"
    else:
        status = "waiting"
    return TenancyFigures(status=status, billed=billed, paid=paid, owed=owed)
