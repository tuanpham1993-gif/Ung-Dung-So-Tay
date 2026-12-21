"""Mã chuyển khoản, VietQR và trang xem hóa đơn công khai (F08, FR-ROOM-05, BR-05, BR-30). Phụ trách: Tuấn.

Quyền do router kiểm tra. Đường công khai chỉ nhận token dài ngẫu nhiên (BR-30); mọi lỗi cùng một 404.
"""

from datetime import date

from app.core.errors import AppError, not_found
from app.repositories.billing_repository import BillingRepository
from app.schemas.payment_info import BankAccountOut, PaymentInfoOut, PublicInvoiceOut, PublicLineOut
from app.services import vietqr
from app.services.bank_catalog import find_bank

SENT = ("sent", "partially_paid", "paid")
_DETAIL_KEYS = ("previous", "reading", "usage", "meter_type")


def ensure_transfer_code(repo: BillingRepository, hid: int, inv) -> None:
    """Cấp mã chuyển khoản một lần (BR-05); có rồi thì giữ nguyên. Trùng thì thử lại, tối đa 5 lần."""
    if inv.transfer_code is not None:
        return
    period = repo.get_period_by_id(hid, inv.period_id)
    if period is None:
        raise not_found("Không tìm thấy kỳ của hóa đơn")
    room = repo.get_room(hid, inv.room_id)
    for _ in range(5):
        code = vietqr.make_transfer_code(room.code if room else "", period.year, period.month)
        # Kiểm trước cho nhanh; hai yêu cầu cùng lúc có thể cùng qua đây, nên việc gán chặn trùng bằng ràng buộc.
        if not repo.transfer_code_exists(code) and repo.try_set_transfer_code(inv, code):
            return
    raise AppError(503, "Chưa cấp được mã chuyển khoản, vui lòng thử lại")


def amount_due(inv) -> int:
    return max(0, inv.total - inv.paid_amount)


class PaymentInfoService:
    def __init__(self, repo: BillingRepository):
        self.repo = repo

    def _qr(self, house, inv) -> tuple[BankAccountOut | None, str | None, str | None]:
        """(tài khoản nhận, ảnh QR, lý do không có QR). Không đoán: ngân hàng ngoài danh sách thì không QR."""
        if inv.status not in SENT:
            return None, None, "not_sent"
        bank = find_bank(house.bank_code)
        account = (house.bank_account_no or "").strip()
        if bank is None or not account:
            return None, None, "no_bank"
        shown = BankAccountOut(bank_name=bank.name, account_no=account, account_name=house.bank_account_name)
        due = amount_due(inv)
        if inv.transfer_code is None:  # hóa đơn gửi từ trước khi có mã: chủ nhà cấp bằng POST
            return shown, None, "no_code"
        if due <= 0:
            return shown, None, "no_amount"
        try:
            payload = vietqr.build_payload(bank.bin, account, due, inv.transfer_code)
        except ValueError:  # số tài khoản gõ sai định dạng: nói như chưa cài, không tạo QR sai
            return None, None, "no_bank"
        return shown, vietqr.qr_svg(payload), None

    def payment_info(self, hid: int, invoice_id: int) -> PaymentInfoOut:
        """Chỉ đọc: người chỉ xem cũng gọi được, không ghi gì."""
        inv = self.repo.get_invoice(hid, invoice_id)
        if inv is None or inv.status == "cancelled":
            raise not_found("Không tìm thấy hóa đơn")
        if inv.status == "draft":
            raise AppError(409, "Hóa đơn còn Nháp, gửi hóa đơn rồi mới có mã chuyển khoản")
        bank, svg, missing = self._qr(self.repo.get_household(hid), inv)
        return PaymentInfoOut(
            transfer_code=inv.transfer_code,
            amount_due=amount_due(inv),
            bank=bank,
            qr_svg=svg,
            qr_missing=missing,
            public_path=f"/hoa-don/{inv.public_token}" if inv.public_token else None,
        )

    def assign_code(self, hid: int, invoice_id: int) -> PaymentInfoOut:
        """Cấp mã chuyển khoản cho hóa đơn đã gửi từ trước khi có mã (người có quyền sửa). Có mã rồi thì giữ nguyên."""
        inv = self.repo.get_invoice(hid, invoice_id, for_update=True)
        if inv is None or inv.status == "cancelled":
            raise not_found("Không tìm thấy hóa đơn")
        if inv.status == "draft":
            raise AppError(409, "Hóa đơn còn Nháp, gửi hóa đơn rồi mới có mã chuyển khoản")
        if inv.transfer_code is None:
            ensure_transfer_code(self.repo, hid, inv)
            self.repo.commit()
        return self.payment_info(hid, invoice_id)

    def public_invoice(self, token: str, today: date) -> PublicInvoiceOut:
        """Người thuê xem không cần đăng nhập. Token sai, hóa đơn Nháp hoặc đã hủy: cùng một 404."""
        inv = self.repo.get_invoice_by_token(token) if 20 <= len(token) <= 64 else None
        if inv is None or inv.status not in SENT:
            raise not_found("Không tìm thấy hóa đơn")
        hid = inv.household_id
        room = self.repo.get_room(hid, inv.room_id)
        tenancy = self.repo.get_tenancy(hid, inv.tenancy_id)
        bank, svg, missing = self._qr(self.repo.get_household(hid), inv)
        overdue = inv.status in ("sent", "partially_paid") and inv.due_date is not None and inv.due_date < today
        lines = [
            PublicLineOut(
                label=ln.label,
                quantity=ln.quantity,
                unit_price=ln.unit_price,
                days=ln.days,
                period_days=ln.period_days,
                amount=ln.amount,
                detail={k: ln.meta[k] for k in _DETAIL_KEYS if k in ln.meta} if ln.meta else None,
            )
            for ln in self.repo.lines_of(hid, [inv.id])
        ]
        return PublicInvoiceOut(
            room_code=room.code if room else "",
            tenant_name=tenancy.display_name if tenancy else "",
            kind=inv.kind,
            status=inv.status,
            display_status="overdue" if overdue and inv.paid_amount < inv.total else inv.status,
            due_date=inv.due_date.isoformat() if inv.due_date else None,
            lines=lines,
            rounding_adjustment=inv.rounding_adjustment,
            total=inv.total,
            paid_amount=inv.paid_amount,
            amount_due=amount_due(inv),
            transfer_code=inv.transfer_code,
            bank=bank,
            qr_svg=svg,
            qr_missing=missing,
        )
