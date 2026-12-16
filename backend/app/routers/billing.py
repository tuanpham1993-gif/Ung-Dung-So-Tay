"""Kỳ, chỉ số, hóa đơn điện lực, tạo và gửi hóa đơn.

Yêu cầu: FR-ROOM-01, 03, 04, 11, BR-01, BR-03, BR-04, BR-08, BR-14, BR-15, BR-21. Phụ trách: Tuấn.
Đọc: mọi thành viên của hộ. Ghi: chủ nhà hoặc người nhà có quyền sửa.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import HouseholdContext, require_can_edit, require_household_member
from app.core.clock import today_vn
from app.core.database import get_db
from app.repositories.billing_repository import BillingRepository
from app.schemas.billing import MeterReadingIn, MeterReadingRow, PeriodOut, UtilityBillIn, UtilityBillOut
from app.services.billing_service import BillingService

router = APIRouter(prefix="/billing", tags=["billing"])
P = "/periods/{year}/{month}"


def get_service(db: Session = Depends(get_db)) -> BillingService:
    return BillingService(BillingRepository(db))


@router.get(P, response_model=PeriodOut)
def get_period(
    year: int, month: int, ctx: HouseholdContext = Depends(require_household_member), svc=Depends(get_service)
):
    """Kỳ (year, month) của hộ: từ ngày chốt tháng đó đến trước ngày chốt tháng sau. Chưa có thì tạo."""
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
