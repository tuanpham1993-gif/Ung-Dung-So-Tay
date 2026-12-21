"""Kỳ, chỉ số, hóa đơn điện lực, tạo và gửi hóa đơn.

Yêu cầu: FR-ROOM-01, 03, 04, 11, BR-01, BR-03, BR-04, BR-08, BR-14, BR-15, BR-21. Phụ trách: Tuấn.
Đọc: mọi thành viên của hộ. Ghi: chủ nhà hoặc người nhà có quyền sửa.
"""

from datetime import date

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import HouseholdContext, require_can_edit, require_household_member
from app.core.clock import today_vn
from app.core.database import get_db
from app.repositories.billing_repository import BillingRepository
from app.schemas.billing import (
    AdjustmentIn,
    FinalInvoiceIn,
    GenerateResult,
    InvoiceOut,
    MeterReadingIn,
    MeterReadingRow,
    MoveInReadingsIn,
    PeriodOut,
    SendAllResult,
    SendRentOnlyIn,
    UtilityBillIn,
    UtilityBillOut,
    UtilityVarianceOut,
)
from app.schemas.payment_info import PaymentInfoOut
from app.services.billing_service import BillingService
from app.services.payment_info_service import PaymentInfoService

router = APIRouter(prefix="/billing", tags=["billing"])
P = "/periods/{year}/{month}"


def get_service(db: Session = Depends(get_db)) -> BillingService:
    return BillingService(BillingRepository(db))


@router.get(P, response_model=PeriodOut)
def get_period(
    year: int, month: int, ctx: HouseholdContext = Depends(require_household_member), svc=Depends(get_service)
):
    """Kỳ (year, month) của hộ: tháng lịch. Chưa có thì tạo."""
    return svc.period(ctx.household_id, year, month)


@router.get(P + "/readings", response_model=list[MeterReadingRow])
def list_readings(
    year: int, month: int, ctx: HouseholdContext = Depends(require_household_member), svc=Depends(get_service)
):
    """Mọi đồng hồ đang dùng kèm chỉ số cũ (tự lấy từ kỳ trước) và chỉ số mới nếu đã nhập."""
    return svc.list_readings(ctx.household_id, year, month)


@router.put(P + "/readings/{meter_id}", response_model=MeterReadingRow)
def save_reading(
    year: int,
    month: int,
    meter_id: int,
    data: MeterReadingIn,
    ctx: HouseholdContext = Depends(require_can_edit),
    svc=Depends(get_service),
):
    """Nhập hoặc sửa chỉ số cuối kỳ của một đồng hồ (FR-ROOM-03, BR-01). Gửi lại cùng dữ liệu không tạo trùng."""
    return svc.save_reading(ctx.household_id, ctx.user.id, year, month, meter_id, data, today_vn())


@router.get(P + "/utility-bills", response_model=list[UtilityBillOut])
def list_utility_bills(
    year: int, month: int, ctx: HouseholdContext = Depends(require_household_member), svc=Depends(get_service)
):
    return svc.list_utility_bills(ctx.household_id, year, month)


@router.put(P + "/utility-bills", response_model=UtilityBillOut)
def save_utility_bill(
    year: int,
    month: int,
    data: UtilityBillIn,
    ctx: HouseholdContext = Depends(require_can_edit),
    svc=Depends(get_service),
):
    """Nhập hoặc sửa hóa đơn điện lực của kỳ (FR-ROOM-11); trả đơn giá bình quân (BR-14)."""
    return svc.save_utility_bill(ctx.household_id, ctx.user.id, year, month, data)


@router.get(P + "/utility-variance", response_model=UtilityVarianceOut | None)
def utility_variance(
    year: int, month: int, ctx: HouseholdContext = Depends(require_household_member), svc=Depends(get_service)
):
    """Chênh lệch điện của kỳ (BR-21); null khi chưa nhập hóa đơn điện lực chung."""
    return svc.utility_variance(ctx.household_id, year, month)


# --- hóa đơn (FR-ROOM-04) ---
@router.post(P + "/invoices/generate", response_model=GenerateResult)
def generate_invoices(
    year: int, month: int, ctx: HouseholdContext = Depends(require_can_edit), svc=Depends(get_service)
):
    """Tạo hoặc cập nhật hóa đơn Nháp cho mọi phòng cho thuê của kỳ. Bấm lại không sinh trùng."""
    return svc.generate(ctx.household_id, ctx.user.id, year, month, today_vn())


@router.get(P + "/invoices", response_model=list[InvoiceOut])
def list_invoices(
    year: int, month: int, ctx: HouseholdContext = Depends(require_household_member), svc=Depends(get_service)
):
    return svc.list_invoices(ctx.household_id, year, month, today_vn())


@router.post(P + "/invoices/send", response_model=SendAllResult)
def send_all(year: int, month: int, ctx: HouseholdContext = Depends(require_can_edit), svc=Depends(get_service)):
    """Gửi mọi hóa đơn Nháp đã đủ dữ liệu; hóa đơn còn cảnh báo giữ ở Nháp."""
    return svc.send_all(ctx.household_id, ctx.user.id, year, month, today_vn())


@router.get("/invoices/{invoice_id}", response_model=InvoiceOut)
def get_invoice(invoice_id: int, ctx: HouseholdContext = Depends(require_household_member), svc=Depends(get_service)):
    return svc.get_invoice(ctx.household_id, invoice_id, today_vn())


@router.post("/invoices/{invoice_id}/send", response_model=InvoiceOut)
def send_invoice(invoice_id: int, ctx: HouseholdContext = Depends(require_can_edit), svc=Depends(get_service)):
    return svc.send(ctx.household_id, ctx.user.id, invoice_id, today_vn())


@router.get("/invoices/{invoice_id}/payment-info", response_model=PaymentInfoOut)
def payment_info(
    invoice_id: int, ctx: HouseholdContext = Depends(require_household_member), db: Session = Depends(get_db)
):
    """Mã chuyển khoản, VietQR theo số còn nợ và đường dẫn xem của hóa đơn đã gửi (FR-ROOM-05, BR-05)."""
    return PaymentInfoService(BillingRepository(db)).payment_info(ctx.household_id, invoice_id)


@router.post("/invoices/{invoice_id}/transfer-code", response_model=PaymentInfoOut)
def assign_transfer_code(
    invoice_id: int, ctx: HouseholdContext = Depends(require_can_edit), db: Session = Depends(get_db)
):
    """Cấp mã chuyển khoản cho hóa đơn gửi từ trước khi có mã (idempotent)."""
    return PaymentInfoService(BillingRepository(db)).assign_code(ctx.household_id, invoice_id)


@router.post("/invoices/{invoice_id}/send-rent-only", response_model=InvoiceOut)
def send_rent_only(
    invoice_id: int,
    data: SendRentOnlyIn,
    ctx: HouseholdContext = Depends(require_can_edit),
    svc=Depends(get_service),
):
    """Gửi trước tiền phòng khi chưa có chỉ số; điện nước gộp vào tháng sau."""
    return svc.send_rent_only(ctx.household_id, ctx.user.id, invoice_id, data, today_vn())


@router.post("/invoices/{invoice_id}/cancel", response_model=InvoiceOut)
def cancel_invoice(invoice_id: int, ctx: HouseholdContext = Depends(require_can_edit), svc=Depends(get_service)):
    """Hủy hóa đơn còn Nháp (BR-04); hóa đơn đã gửi phải lập bản điều chỉnh."""
    return svc.cancel(ctx.household_id, ctx.user.id, invoice_id, today_vn())


@router.get("/tenancies/{tenancy_id}/move-in-meters", response_model=list[MeterReadingRow])
def move_in_meters(
    tenancy_id: int, ctx: HouseholdContext = Depends(require_household_member), svc=Depends(get_service)
):
    return svc.move_in_meters(ctx.household_id, tenancy_id)


@router.put("/tenancies/{tenancy_id}/move-in-readings", response_model=list[MeterReadingRow])
def save_move_in_readings(
    tenancy_id: int,
    data: MoveInReadingsIn,
    ctx: HouseholdContext = Depends(require_can_edit),
    svc=Depends(get_service),
):
    """Ghi chỉ số điện nước lúc nhận phòng; tiền điện nước của người thuê tính từ số này."""
    return svc.save_move_in_readings(ctx.household_id, ctx.user.id, tenancy_id, data)


@router.post("/invoices/{invoice_id}/adjustments", response_model=InvoiceOut, status_code=status.HTTP_201_CREATED)
def add_adjustment(
    invoice_id: int,
    data: AdjustmentIn,
    ctx: HouseholdContext = Depends(require_can_edit),
    svc=Depends(get_service),
):
    """Bản điều chỉnh của hóa đơn đã gửi (BR-03), bắt buộc ghi lý do."""
    return svc.add_adjustment(ctx.household_id, ctx.user.id, invoice_id, data, today_vn())


@router.post("/tenancies/{tenancy_id}/move-in-invoice", response_model=InvoiceOut)
def move_in_invoice(tenancy_id: int, ctx: HouseholdContext = Depends(require_can_edit), svc=Depends(get_service)):
    """Hóa đơn lúc vào ở: cọc và tiền phòng tới hết tháng."""
    return svc.move_in_invoice(ctx.household_id, ctx.user.id, tenancy_id, today_vn())


@router.post("/tenancies/{tenancy_id}/final-invoice", response_model=InvoiceOut)
def final_invoice(
    tenancy_id: int,
    data: FinalInvoiceIn,
    ctx: HouseholdContext = Depends(require_can_edit),
    svc=Depends(get_service),
):
    """Hóa đơn cuối kỳ khi trả phòng: điện nước theo chỉ số ngày trả, phí cố định tính đến ngày trả (BR-15)."""
    return svc.create_final_invoice(ctx.household_id, ctx.user.id, tenancy_id, data, today_vn())


@router.get("/tenancies/{tenancy_id}/final-meters", response_model=list[MeterReadingRow])
def final_meters(
    tenancy_id: int,
    end_date: date,
    ctx: HouseholdContext = Depends(require_household_member),
    svc=Depends(get_service),
):
    """Đồng hồ riêng của phòng kèm chỉ số cũ, để ghi chỉ số ngày trả phòng."""
    return svc.final_meters(ctx.household_id, tenancy_id, end_date)
