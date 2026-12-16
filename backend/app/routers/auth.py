"""Đăng ký, đăng nhập, cấp và khóa tài khoản.

Yêu cầu: FR-AUTH-01..05. Phụ trách: Tuấn.
"""

from fastapi import APIRouter, Depends, status

from app.api.deps import (
    HouseholdContext,
    get_auth_repository,
    get_auth_service,
    get_current_user,
    get_user_allow_password_change,
    require_owner,
)
from app.models import User
from app.repositories.auth_repository import AuthRepository
from app.schemas.auth import (
    ChangePasswordRequest,
    CreatedAccountOut,
    CreateFamilyAccountRequest,
    LoginRequest,
    MembershipOut,
    MeOut,
    ProfileOut,
    ProfileUpdate,
    RefreshRequest,
    RegisterRequest,
    TokenPair,
)
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=TokenPair, status_code=status.HTTP_201_CREATED)
def register(data: RegisterRequest, service: AuthService = Depends(get_auth_service)):
    return service.register(data)


@router.post("/login", response_model=TokenPair)
def login(data: LoginRequest, service: AuthService = Depends(get_auth_service)):
    return service.login(data)


@router.post("/refresh", response_model=TokenPair)
def refresh(data: RefreshRequest, service: AuthService = Depends(get_auth_service)):
    return service.refresh(data.refresh_token)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(user: User = Depends(get_user_allow_password_change), service: AuthService = Depends(get_auth_service)):
    service.logout(user)


@router.post("/change-password", response_model=TokenPair)
def change_password(
    data: ChangePasswordRequest,
    user: User = Depends(get_user_allow_password_change),
    service: AuthService = Depends(get_auth_service),
):
    return service.change_password(user, data)


@router.get("/me", response_model=MeOut)
def me(user: User = Depends(get_user_allow_password_change), repo: AuthRepository = Depends(get_auth_repository)):
    return MeOut(
        id=user.id,
        display_name=user.display_name,
        username=user.username,
        phone=user.phone,
        email=user.email,
        is_system_admin=user.is_system_admin,
        must_change_password=user.must_change_password,
        memberships=[MembershipOut.model_validate(m) for m in repo.list_memberships(user.id)],
    )


@router.get("/me/profile", response_model=ProfileOut)
def get_profile(user: User = Depends(get_current_user), service: AuthService = Depends(get_auth_service)):
    return service.get_profile(user)


@router.patch("/me/profile", response_model=ProfileOut)
def update_profile(
    data: ProfileUpdate, user: User = Depends(get_current_user), service: AuthService = Depends(get_auth_service)
):
    return service.update_profile(user, data)


@router.post("/members", response_model=CreatedAccountOut, status_code=status.HTTP_201_CREATED)
def create_family_account(
    data: CreateFamilyAccountRequest,
    ctx: HouseholdContext = Depends(require_owner),
    service: AuthService = Depends(get_auth_service),
):
    return service.create_family_account(ctx.user, ctx.household_id, data)


@router.put("/members/{user_id}/can-edit", status_code=status.HTTP_204_NO_CONTENT)
def set_can_edit(
    user_id: int,
    can_edit: bool,
    ctx: HouseholdContext = Depends(require_owner),
    service: AuthService = Depends(get_auth_service),
):
    service.set_can_edit(ctx.user, ctx.household_id, user_id, can_edit)
