"""Danh mục tỉnh, thành và phường, xã hiện hành (từ 1/7/2025) cho ô địa chỉ sổ xuống (F02, đăng ký nhà)."""

from fastapi import APIRouter, Depends

from app.api.deps import get_current_user
from app.core.errors import not_found
from app.schemas.households import AdminUnitOut
from app.services import dia_gioi

router = APIRouter(prefix="/admin-units", tags=["admin-units"], dependencies=[Depends(get_current_user)])


@router.get("/provinces", response_model=list[AdminUnitOut])
def provinces():
    return dia_gioi.list_provinces()


@router.get("/provinces/{code}/wards", response_model=list[AdminUnitOut])
def wards(code: str):
    found = dia_gioi.list_wards(code)
    if found is None:
        raise not_found()
    return found
