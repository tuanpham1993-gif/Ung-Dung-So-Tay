"""Thiết lập nhà: cài đặt hộ, dãy, lầu, phòng, loại xe.

Yêu cầu: FR-SET-01..09, BR-02, BR-13, BR-16, BR-17, BR-19. Phụ trách: Tuấn.
Đọc: mọi thành viên của hộ. Ghi: chủ nhà hoặc người nhà có quyền sửa (SRS mục 4).
"""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import HouseholdContext, require_can_edit, require_household_member, require_owner
from app.core.clock import today_vn
from app.core.database import get_db
from app.repositories.households_repository import HouseholdsRepository
from app.schemas.households import (
    BuildingIn,
    BuildingOut,
    FloorIn,
    FloorOut,
    FloorUpdate,
    HouseholdOut,
    HouseholdUpdate,
    HouseRegistrationIn,
    HouseRegistrationOut,
    RoomCategoryIn,
    RoomCategoryOut,
    RoomCategoryUpdate,
    RoomIn,
    RoomOut,
    RoomUpdate,
    StructureBulkIn,
    StructureOut,
    VehicleTypeIn,
    VehicleTypeOut,
    VehicleTypeUpdate,
)
from app.services.households_service import HouseholdsService

router = APIRouter(prefix="/households/current", tags=["households"])


def get_service(db: Session = Depends(get_db)) -> HouseholdsService:
    return HouseholdsService(HouseholdsRepository(db))


@router.get("", response_model=HouseholdOut)
def get_settings(
    ctx: HouseholdContext = Depends(require_household_member), svc: HouseholdsService = Depends(get_service)
):
    return svc.get_settings(ctx.household_id)


@router.patch("", response_model=HouseholdOut)
def update_settings(
    data: HouseholdUpdate,
    ctx: HouseholdContext = Depends(require_can_edit),
    svc: HouseholdsService = Depends(get_service),
):
    return svc.update_settings(ctx.household_id, ctx.user.id, data, today_vn())


@router.post("/closing-day/confirm", response_model=HouseholdOut)
def confirm_closing_day(ctx: HouseholdContext = Depends(require_owner), svc: HouseholdsService = Depends(get_service)):
    """Chủ nhà xác nhận ngày chốt mới đang chờ (BR-27). Người nhà không có quyền này."""
    return svc.confirm_closing_day(ctx.household_id, ctx.user.id, today_vn())


@router.post("/closing-day/cancel", response_model=HouseholdOut)
def cancel_closing_day(ctx: HouseholdContext = Depends(require_owner), svc: HouseholdsService = Depends(get_service)):
    """Giữ ngày chốt cũ, bỏ đề nghị đang chờ."""
    return svc.cancel_closing_day(ctx.household_id, ctx.user.id)


@router.put("/registration", response_model=HouseRegistrationOut)
def register_house(
    data: HouseRegistrationIn,
    ctx: HouseholdContext = Depends(require_owner),
    svc: HouseholdsService = Depends(get_service),
):
    """Đăng ký nhà (F02): kiểu nhà và địa chỉ nhà cho thuê. Chỉ chủ nhà."""
    return svc.register_house(ctx.household_id, ctx.user.id, data)


@router.post("/complete-setup", response_model=HouseholdOut)
def complete_setup(ctx: HouseholdContext = Depends(require_can_edit), svc: HouseholdsService = Depends(get_service)):
    return svc.complete_setup(ctx.household_id, ctx.user.id)


@router.get("/structure", response_model=StructureOut)
def get_structure(
    ctx: HouseholdContext = Depends(require_household_member), svc: HouseholdsService = Depends(get_service)
):
    return svc.get_structure(ctx.household_id)


@router.post("/structure/bulk", response_model=StructureOut, status_code=status.HTTP_201_CREATED)
def bulk_structure(
    data: StructureBulkIn,
    ctx: HouseholdContext = Depends(require_can_edit),
    svc: HouseholdsService = Depends(get_service),
):
    return svc.bulk_structure(ctx.household_id, ctx.user.id, data)


@router.post("/buildings", response_model=BuildingOut, status_code=status.HTTP_201_CREATED)
def create_building(
    data: BuildingIn, ctx: HouseholdContext = Depends(require_can_edit), svc: HouseholdsService = Depends(get_service)
):
    return svc.create_building(ctx.household_id, data)


@router.patch("/buildings/{building_id}", response_model=BuildingOut)
def rename_building(
    building_id: int,
    data: BuildingIn,
    ctx: HouseholdContext = Depends(require_can_edit),
    svc: HouseholdsService = Depends(get_service),
):
    return svc.rename_building(ctx.household_id, building_id, data)


@router.delete("/buildings/{building_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_building(
    building_id: int, ctx: HouseholdContext = Depends(require_can_edit), svc: HouseholdsService = Depends(get_service)
):
    svc.delete_building(ctx.household_id, building_id)


@router.post("/floors", response_model=FloorOut, status_code=status.HTTP_201_CREATED)
def create_floor(
    data: FloorIn, ctx: HouseholdContext = Depends(require_can_edit), svc: HouseholdsService = Depends(get_service)
):
    return svc.create_floor(ctx.household_id, data)


@router.patch("/floors/{floor_id}", response_model=FloorOut)
def update_floor(
    floor_id: int,
    data: FloorUpdate,
    ctx: HouseholdContext = Depends(require_can_edit),
    svc: HouseholdsService = Depends(get_service),
):
    return svc.update_floor(ctx.household_id, floor_id, data)


@router.delete("/floors/{floor_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_floor(
    floor_id: int, ctx: HouseholdContext = Depends(require_can_edit), svc: HouseholdsService = Depends(get_service)
):
    svc.delete_floor(ctx.household_id, floor_id)


@router.post("/rooms", response_model=RoomOut, status_code=status.HTTP_201_CREATED)
def create_room(
    data: RoomIn, ctx: HouseholdContext = Depends(require_can_edit), svc: HouseholdsService = Depends(get_service)
):
    return svc.create_room(ctx.household_id, data)


@router.patch("/rooms/{room_id}", response_model=RoomOut)
def update_room(
    room_id: int,
    data: RoomUpdate,
    ctx: HouseholdContext = Depends(require_can_edit),
    svc: HouseholdsService = Depends(get_service),
):
    return svc.update_room(ctx.household_id, ctx.user.id, room_id, data)


@router.delete("/rooms/{room_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_room(
    room_id: int, ctx: HouseholdContext = Depends(require_can_edit), svc: HouseholdsService = Depends(get_service)
):
    svc.delete_room(ctx.household_id, ctx.user.id, room_id)


@router.get("/room-categories", response_model=list[RoomCategoryOut])
def list_room_categories(
    ctx: HouseholdContext = Depends(require_household_member), svc: HouseholdsService = Depends(get_service)
):
    return svc.list_room_categories(ctx.household_id)


@router.post("/room-categories", response_model=RoomCategoryOut, status_code=status.HTTP_201_CREATED)
def create_room_category(
    data: RoomCategoryIn,
    ctx: HouseholdContext = Depends(require_can_edit),
    svc: HouseholdsService = Depends(get_service),
):
    return svc.create_room_category(ctx.household_id, ctx.user.id, data)


@router.patch("/room-categories/{cat_id}", response_model=RoomCategoryOut)
def update_room_category(
    cat_id: int,
    data: RoomCategoryUpdate,
    ctx: HouseholdContext = Depends(require_can_edit),
    svc: HouseholdsService = Depends(get_service),
):
    return svc.update_room_category(ctx.household_id, ctx.user.id, cat_id, data)


@router.delete("/room-categories/{cat_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_room_category(
    cat_id: int, ctx: HouseholdContext = Depends(require_can_edit), svc: HouseholdsService = Depends(get_service)
):
    svc.delete_room_category(ctx.household_id, ctx.user.id, cat_id)


@router.get("/vehicle-types", response_model=list[VehicleTypeOut])
def list_vehicle_types(
    ctx: HouseholdContext = Depends(require_household_member), svc: HouseholdsService = Depends(get_service)
):
    return svc.list_vehicle_types(ctx.household_id)


@router.post("/vehicle-types", response_model=VehicleTypeOut, status_code=status.HTTP_201_CREATED)
def create_vehicle_type(
    data: VehicleTypeIn,
    ctx: HouseholdContext = Depends(require_can_edit),
    svc: HouseholdsService = Depends(get_service),
):
    return svc.create_vehicle_type(ctx.household_id, ctx.user.id, data)


@router.patch("/vehicle-types/{vt_id}", response_model=VehicleTypeOut)
def update_vehicle_type(
    vt_id: int,
    data: VehicleTypeUpdate,
    ctx: HouseholdContext = Depends(require_can_edit),
    svc: HouseholdsService = Depends(get_service),
):
    return svc.update_vehicle_type(ctx.household_id, ctx.user.id, vt_id, data)
