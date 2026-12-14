"""Bảng phí: khoản phí, giá 3 cấp, lịch sử giá, bật/tắt theo phòng.

Yêu cầu: FR-SET-03, 04, 08, BR-02, BR-17. Phụ trách: Tuấn.
Đọc: mọi thành viên của hộ. Ghi: chủ nhà hoặc người nhà có quyền sửa (SRS mục 4).
"""
from datetime import date

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import HouseholdContext, require_can_edit, require_household_member
from app.core.database import get_db
from app.repositories.fees_repository import FeesRepository
from app.repositories.households_repository import HouseholdsRepository
from app.schemas.fees import (
    CopyFromRoomIn,
    FeeTemplateIn,
    FeeTemplateOut,
    FeeTemplateUpdate,
    PriceIn,
    PriceOut,
    ResolvedPriceOut,
    RoomFeeIn,
)
from app.services.fees_service import FeesService

router = APIRouter(prefix="/fees", tags=["fees"])


def get_service(db: Session = Depends(get_db)) -> FeesService:
    return FeesService(FeesRepository(db), HouseholdsRepository(db))


@router.get("", response_model=list[FeeTemplateOut])
def list_templates(include_inactive: bool = False, ctx: HouseholdContext = Depends(require_household_member),
                   svc: FeesService = Depends(get_service)):
    return svc.list_templates(ctx.household_id, include_inactive)


@router.post("", response_model=FeeTemplateOut, status_code=status.HTTP_201_CREATED)
def create_template(data: FeeTemplateIn, ctx: HouseholdContext = Depends(require_can_edit),
                    svc: FeesService = Depends(get_service)):
    return svc.create_template(ctx.household_id, ctx.user.id, data)


@router.patch("/{template_id}", response_model=FeeTemplateOut)
def update_template(template_id: int, data: FeeTemplateUpdate, ctx: HouseholdContext = Depends(require_can_edit),
                    svc: FeesService = Depends(get_service)):
    return svc.update_template(ctx.household_id, ctx.user.id, template_id, data)


@router.get("/{template_id}/prices", response_model=list[PriceOut])
def list_prices(template_id: int, ctx: HouseholdContext = Depends(require_household_member),
                svc: FeesService = Depends(get_service)):
    return svc.list_prices(ctx.household_id, template_id)


@router.put("/{template_id}/prices", response_model=list[PriceOut])
def set_prices(template_id: int, data: PriceIn, ctx: HouseholdContext = Depends(require_can_edit),
               svc: FeesService = Depends(get_service)):
    return svc.set_prices(ctx.household_id, ctx.user.id, template_id, data)


@router.delete("/{template_id}/prices/{price_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_price(template_id: int, price_id: int, ctx: HouseholdContext = Depends(require_can_edit),
                 svc: FeesService = Depends(get_service)):
    svc.delete_price(ctx.household_id, ctx.user.id, template_id, price_id)


@router.get("/{template_id}/resolved", response_model=list[ResolvedPriceOut])
def resolved_prices(template_id: int, period: date | None = None,
                    ctx: HouseholdContext = Depends(require_household_member),
                    svc: FeesService = Depends(get_service)):
    return svc.resolved_prices(ctx.household_id, template_id, period or date.today())


@router.put("/{template_id}/rooms/{room_id}", status_code=status.HTTP_204_NO_CONTENT)
def set_room_fee(template_id: int, room_id: int, data: RoomFeeIn, ctx: HouseholdContext = Depends(require_can_edit),
                 svc: FeesService = Depends(get_service)):
    svc.set_room_fee(ctx.household_id, ctx.user.id, template_id, room_id, data.enabled)


@router.post("/copy-from-room")
def copy_from_room(data: CopyFromRoomIn, ctx: HouseholdContext = Depends(require_can_edit),
                   svc: FeesService = Depends(get_service)) -> dict[str, int]:
    return {"copied_rooms": svc.copy_from_room(ctx.household_id, ctx.user.id, data)}
