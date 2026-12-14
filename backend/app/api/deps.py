"""Dependency dùng chung cho mọi router. Phụ trách: Tuấn – skill sotay-auth-permission.

Mọi endpoint nghiệp vụ PHẢI dùng một trong các dependency dưới đây; không tự kiểm tra quyền trong router.
"""
from app.core.database import get_db  # noqa: F401


def get_current_user():
    """TODO(Tuấn): đọc token, trả user; chặn khi must_change_password (FR-AUTH-04)."""
    raise NotImplementedError


def require_household_member():
    """TODO(Tuấn): trả (user, membership) của hộ người gọi; household_id lấy từ membership."""
    raise NotImplementedError


def require_can_edit():
    """TODO(Tuấn): chủ nhà, hoặc người nhà có can_edit = true."""
    raise NotImplementedError


def require_room_access(room_id: int):
    """TODO(Tuấn): người thuê chỉ vào được phòng của lượt thuê đang hiệu lực (BR-10)."""
    raise NotImplementedError


def require_system_admin():
    """TODO(Tuấn): cờ is_system_admin trên users; không cho đọc sổ chi tiêu."""
    raise NotImplementedError
