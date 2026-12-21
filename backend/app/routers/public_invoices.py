"""Xem hóa đơn bằng đường dẫn riêng, không cần đăng nhập (F08, FR-ROOM-05, BR-30). Phụ trách: Tuấn.

Chỉ đọc. Giới hạn số lần gọi theo IP để không dò được đường dẫn; mọi lỗi cùng một 404.
"""

from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session

from app.core.clock import today_vn
from app.core.database import get_db
from app.core.rate_limit import limit_public
from app.repositories.billing_repository import BillingRepository
from app.schemas.payment_info import PublicInvoiceOut
from app.services.payment_info_service import PaymentInfoService

router = APIRouter(prefix="/public/invoices", tags=["public"], dependencies=[Depends(limit_public)])


@router.get("/{token}", response_model=PublicInvoiceOut)
def view_invoice(token: str, response: Response, db: Session = Depends(get_db)):
    response.headers["Cache-Control"] = "no-store"  # có tên, tài khoản nhận tiền: không để trung gian lưu lại
    response.headers["Referrer-Policy"] = "no-referrer"
    return PaymentInfoService(BillingRepository(db)).public_invoice(token, today_vn())
