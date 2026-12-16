"""Người thuê, lượt thuê, xe, trả phòng, hoàn cọc.

Yêu cầu: FR-ROOM-02, FR-ROOM-09, BR-06, BR-20, BR-22. Phụ trách: Tuấn.
Đọc: mọi thành viên của hộ. Ghi: chủ nhà hoặc người nhà có quyền sửa (SRS mục 4).
"""

from datetime import date

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import HouseholdContext, require_can_edit, require_household_member
from app.core.clock import today_vn
from app.core.database import get_db
from app.repositories.billing_repository import BillingRepository
from app.repositories.households_repository import HouseholdsRepository
from app.repositories.tenancies_repository import TenanciesRepository
from app.schemas.tenancies import (
    MoveOutIn,
    MoveOutNoticeIn,
    MoveOutResult,
    RefundProposalOut,
    TenancyIn,
    TenancyOut,
    TenancyUpdate,
    TenancyVehicleIn,
)
from app.services.billing_service import BillingService
from app.services.tenancies_service import TenanciesService

router = APIRouter(prefix="/tenancies", tags=["tenancies"])


def get_service(db: Session = Depends(get_db)) -> TenanciesService:
    return TenanciesService(TenanciesRepository(db), HouseholdsRepository(db), BillingService(BillingRepository(db)))


@router.get("", response_model=list[TenancyOut])
def list_active(
    ctx: HouseholdContext = Depends(require_household_member), svc: TenanciesService = Depends(get_service)
):
    """Các lượt thuê đang hiệu lực của hộ."""
    return svc.list_active(ctx.household_id)


@router.post("", response_model=TenancyOut, status_code=status.HTTP_201_CREATED)
def check_in(
    data: TenancyIn, ctx: HouseholdContext = Depends(require_can_edit), svc: TenanciesService = Depends(get_service)
):
    return svc.check_in(ctx.household_id, ctx.user.id, data)


@router.get("/{tenancy_id}", response_model=TenancyOut)
def get_tenancy(
    tenancy_id: int,
    ctx: HouseholdContext = Depends(require_household_member),
    svc: TenanciesService = Depends(get_service),
):
    return svc.get(ctx.household_id, tenancy_id)


@router.patch("/{tenancy_id}", response_model=TenancyOut)
def update_tenancy(
    tenancy_id: int,
    data: TenancyUpdate,
    ctx: HouseholdContext = Depends(require_can_edit),
    svc: TenanciesService = Depends(get_service),
):
    return svc.update(ctx.household_id, ctx.user.id, tenancy_id, data)


@router.post("/{tenancy_id}/vehicles", response_model=TenancyOut, status_code=status.HTTP_201_CREATED)
def add_vehicle(
    tenancy_id: int,
    data: TenancyVehicleIn,
    ctx: HouseholdContext = Depends(require_can_edit),
    svc: TenanciesService = Depends(get_service),
):
    return svc.add_vehicle(ctx.household_id, ctx.user.id, tenancy_id, data, today_vn())


@router.delete("/{tenancy_id}/vehicles/{vehicle_id}", response_model=TenancyOut)
def remove_vehicle(
    tenancy_id: int,
    vehicle_id: int,
    ctx: HouseholdContext = Depends(require_can_edit),
    svc: TenanciesService = Depends(get_service),
):
    return svc.remove_vehicle(ctx.household_id, ctx.user.id, tenancy_id, vehicle_id, today_vn())


@router.post("/{tenancy_id}/move-out-notice", response_model=TenancyOut)
def record_move_out_notice(
    tenancy_id: int,
    data: MoveOutNoticeIn,
    ctx: HouseholdContext = Depends(require_can_edit),
    svc: TenanciesService = Depends(get_service),
):
    """Ghi ngày người thuê báo trả phòng (FR-ROOM-09)."""
    return svc.record_notice(ctx.household_id, ctx.user.id, tenancy_id, data, today_vn())


@router.get("/{tenancy_id}/refund-proposal", response_model=RefundProposalOut)
def get_refund_proposal(
    tenancy_id: int,
    end_date: date,
    ctx: HouseholdContext = Depends(require_household_member),
    svc: TenanciesService = Depends(get_service),
):
    """Đề xuất hoàn cọc nếu trả phòng vào end_date (BR-20)."""
    return svc.refund_proposal(ctx.household_id, tenancy_id, end_date)


@router.post("/{tenancy_id}/move-out", response_model=MoveOutResult)
def move_out(
    tenancy_id: int,
    data: MoveOutIn,
    ctx: HouseholdContext = Depends(require_can_edit),
    svc: TenanciesService = Depends(get_service),
):
    """Chốt trả phòng: quyết định hoàn cọc, du di có ghi chú (BR-22), khóa tài khoản người thuê (FR-AUTH-05)."""
    return svc.move_out(ctx.household_id, ctx.user.id, tenancy_id, data, today_vn())
