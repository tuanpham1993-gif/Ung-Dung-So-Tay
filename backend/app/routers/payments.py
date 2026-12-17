"""Thu tiền: nút Đã thu, hủy lần thu (F08, FR-ROOM-06) và bảng thu của kỳ (F07, FR-ROOM-01). Phụ trách: Tuấn.

Đọc: mọi thành viên của hộ. Ghi: chủ nhà hoặc người nhà có quyền sửa. VietQR, webhook (FR-ROOM-05, 07) làm sau.
"""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import HouseholdContext, require_can_edit, require_household_member
from app.core.clock import today_vn
from app.core.database import get_db
from app.repositories.billing_repository import BillingRepository
from app.repositories.payments_repository import PaymentsRepository
from app.schemas.payments import CollectionOut, PaymentIn, PaymentOut, PaymentResult, VoidIn
from app.services.billing_service import BillingService
from app.services.payments_service import PaymentsService

router = APIRouter(prefix="/billing", tags=["payments"])


def get_service(db: Session = Depends(get_db)) -> PaymentsService:
    return PaymentsService(PaymentsRepository(db), BillingService(BillingRepository(db)))


@router.get("/periods/{year}/{month}/collection", response_model=CollectionOut)
def collection(
    year: int, month: int, ctx: HouseholdContext = Depends(require_household_member), svc=Depends(get_service)
):
    """Phòng theo lầu, ai đã đóng, ai còn nợ, tổng phải thu, đã thu, còn nợ của kỳ."""
    return svc.collection(ctx.household_id, year, month, today_vn())


@router.get("/invoices/{invoice_id}/payments", response_model=list[PaymentOut])
def list_payments(invoice_id: int, ctx: HouseholdContext = Depends(require_household_member), svc=Depends(get_service)):
    return svc.list_payments(ctx.household_id, invoice_id)


@router.post("/invoices/{invoice_id}/payments", response_model=PaymentResult, status_code=status.HTTP_201_CREATED)
def record_payment(
    invoice_id: int,
    data: PaymentIn,
    ctx: HouseholdContext = Depends(require_can_edit),
    svc=Depends(get_service),
):
    """Nút Đã thu. Bỏ trống số tiền = thu hết số còn lại. Gửi lại cùng idempotency_key không ghi thêm."""
    return svc.record(ctx.household_id, ctx.user.id, invoice_id, data, today_vn())


@router.post("/payments/{payment_id}/void", response_model=PaymentResult)
def void_payment(
    payment_id: int,
    data: VoidIn,
    ctx: HouseholdContext = Depends(require_can_edit),
    svc=Depends(get_service),
):
    """Hủy lần thu ghi nhầm (bắt buộc lý do). Không xóa; hóa đơn tính lại số đã trả."""
    return svc.void(ctx.household_id, ctx.user.id, payment_id, data, today_vn())
