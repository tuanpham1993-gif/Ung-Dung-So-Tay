"""Đồng hồ điện nước: riêng, chung, không có đồng hồ.

Yêu cầu: FR-SET-05, BR-13. Phụ trách: Tuấn.
Đọc: mọi thành viên của hộ. Ghi: chủ nhà hoặc người nhà có quyền sửa (SRS mục 4).
"""
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import HouseholdContext, require_can_edit, require_household_member
from app.core.database import get_db
from app.repositories.households_repository import HouseholdsRepository
from app.repositories.meters_repository import MetersRepository
from app.schemas.meters import MeterIn, MeterOut, MeterRoomIn, MeterUpdate
from app.services.meters_service import MetersService

router = APIRouter(prefix="/meters", tags=["meters"])


def get_service(db: Session = Depends(get_db)) -> MetersService:
    return MetersService(MetersRepository(db), HouseholdsRepository(db))


@router.get("", response_model=list[MeterOut])
def list_meters(include_inactive: bool = False, ctx: HouseholdContext = Depends(require_household_member),
                svc: MetersService = Depends(get_service)):
    return svc.list_meters(ctx.household_id, include_inactive)


@router.post("", response_model=MeterOut, status_code=status.HTTP_201_CREATED)
def create_meter(data: MeterIn, ctx: HouseholdContext = Depends(require_can_edit),
                 svc: MetersService = Depends(get_service)):
    return svc.create_meter(ctx.household_id, ctx.user.id, data)


@router.get("/{meter_id}", response_model=MeterOut)
def get_meter(meter_id: int, ctx: HouseholdContext = Depends(require_household_member),
              svc: MetersService = Depends(get_service)):
    return svc.get_meter(ctx.household_id, meter_id)


@router.patch("/{meter_id}", response_model=MeterOut)
def update_meter(meter_id: int, data: MeterUpdate, ctx: HouseholdContext = Depends(require_can_edit),
                 svc: MetersService = Depends(get_service)):
    return svc.update_meter(ctx.household_id, ctx.user.id, meter_id, data)


@router.put("/{meter_id}/rooms", response_model=MeterOut)
def set_rooms(meter_id: int, items: list[MeterRoomIn], ctx: HouseholdContext = Depends(require_can_edit),
              svc: MetersService = Depends(get_service)):
    return svc.set_rooms(ctx.household_id, ctx.user.id, meter_id, items)
