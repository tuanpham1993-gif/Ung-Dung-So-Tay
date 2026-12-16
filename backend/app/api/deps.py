"""Dependency dùng chung cho mọi router. Phụ trách: Tuấn – skill sotay-auth-permission.

Mọi endpoint nghiệp vụ PHẢI dùng một trong các dependency dưới đây; không tự kiểm tra quyền trong router.
household_id luôn lấy từ membership của người gọi (đã kiểm tra), không tin giá trị client gửi.
"""

from dataclasses import dataclass

from fastapi import Depends, Header
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.errors import AppError, forbidden, not_found, unauthorized
from app.core.security import decode_token
from app.models import Membership, User
from app.repositories.auth_repository import AuthRepository
from app.services.auth_service import AuthService

_bearer = HTTPBearer(auto_error=False)


def get_auth_repository(db: Session = Depends(get_db)) -> AuthRepository:
    return AuthRepository(db)


def get_auth_service(repo: AuthRepository = Depends(get_auth_repository)) -> AuthService:
    return AuthService(repo)


def get_user_allow_password_change(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
    repo: AuthRepository = Depends(get_auth_repository),
) -> User:
    """Người dùng đang đăng nhập, kể cả khi còn bị bắt đổi mật khẩu (chỉ dùng cho API đổi mật khẩu, đăng xuất)."""
    claims = decode_token(credentials.credentials, "access") if credentials else None
    user = repo.get_user(int(claims["sub"])) if claims else None
    if user is None or user.status != "active":
        raise unauthorized()
    return user


def get_current_user(user: User = Depends(get_user_allow_password_change)) -> User:
    """FR-AUTH-04: chặn mọi API khác cho tới khi đổi mật khẩu."""
    if user.must_change_password:
        raise AppError(403, "Bạn cần đổi mật khẩu trước khi tiếp tục")
    return user


@dataclass
class HouseholdContext:
    user: User
    membership: Membership

    @property
    def household_id(self) -> int:
        return self.membership.household_id


def require_household_member(
    user: User = Depends(get_current_user),
    repo: AuthRepository = Depends(get_auth_repository),
    x_household_id: int | None = Header(default=None),
) -> HouseholdContext:
    """Trả (user, membership) của hộ người gọi. Người thuê không có membership nên không qua được đây.

    Người thuộc nhiều hộ chọn hộ bằng header X-Household-Id; giá trị này luôn được đối chiếu với membership.
    Hộ không thuộc về người gọi trả 404 (không lộ hộ đó có tồn tại).
    """
    memberships = repo.list_memberships(user.id)
    if x_household_id is not None:
        membership = next((m for m in memberships if m.household_id == x_household_id), None)
        if membership is None:
            raise not_found()
    elif len(memberships) == 1:
        membership = memberships[0]
    elif not memberships:
        raise forbidden()
    else:
        raise AppError(400, "Bạn thuộc nhiều hộ, hãy chọn hộ (header X-Household-Id)")
    return HouseholdContext(user=user, membership=membership)


def require_owner(ctx: HouseholdContext = Depends(require_household_member)) -> HouseholdContext:
    if ctx.membership.role != "owner":
        raise forbidden()
    return ctx


def require_can_edit(ctx: HouseholdContext = Depends(require_household_member)) -> HouseholdContext:
    """Chủ nhà, hoặc người nhà có can_edit = true."""
    if ctx.membership.role != "owner" and not ctx.membership.can_edit:
        raise forbidden()
    return ctx


def require_room_access(room_id: int):
    """TODO(Tuấn): người thuê chỉ vào được phòng của lượt thuê đang hiệu lực (BR-10). Làm cùng bảng tenancies."""
    raise NotImplementedError


def require_system_admin(user: User = Depends(get_current_user)) -> User:
    """Cờ is_system_admin trên users. Chỉ mở API quản trị gói/tài khoản; không dùng để đọc dữ liệu hộ."""
    if not user.is_system_admin:
        raise forbidden()
    return user
