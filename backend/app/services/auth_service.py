"""Đăng ký, đăng nhập, cấp và khóa tài khoản.

Yêu cầu: FR-AUTH-01..05, NFR-04, NFR-07. Phụ trách: Tuấn.
Chưa làm (cần bảng tenancies): cấp/đặt lại/khóa tài khoản PHÒNG (FR-AUTH-03 phần phòng, FR-AUTH-04 đặt lại, FR-AUTH-05).
"""

import re
import secrets
from datetime import UTC, datetime, timedelta

from app.core.errors import AppError, forbidden, unauthorized
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.models import User
from app.repositories.auth_repository import AuthRepository
from app.schemas.auth import (
    ChangePasswordRequest,
    CreatedAccountOut,
    CreateFamilyAccountRequest,
    LoginRequest,
    ProfileOut,
    ProfileUpdate,
    RegisterRequest,
    TokenPair,
)

MAX_FAILED_LOGINS = 5  # NFR-04
LOCK_MINUTES = 15
_BAD_LOGIN = "Sai tài khoản hoặc mật khẩu"


_PHONE_LIKE = re.compile(r"^\+?[\d\s.\-()]{8,}$")


def normalize_phone(value: str) -> str:
    """Số điện thoại về dạng chỉ có chữ số: bỏ khoảng trắng, dấu chấm, gạch, ngoặc; +84 / 84 đổi thành 0."""
    digits = re.sub(r"\D", "", value)
    if digits.startswith("84") and len(digits) == 11:
        digits = "0" + digits[2:]
    return digits


def normalize_login(value: str) -> str:
    """Tên đăng nhập và email: bỏ khoảng trắng hai đầu, không phân biệt hoa thường."""
    return value.strip().lower()


def login_candidates(value: str) -> list[str]:
    """Các dạng để thử khi đăng nhập: nhập "090 123 4567" hay "+84901234567" đều khớp số "0901234567"."""
    raw = normalize_login(value)
    if _PHONE_LIKE.match(raw):
        phone = normalize_phone(raw)
        return [raw, phone] if phone != raw else [raw]
    return [raw]


def _plain(value):
    return value.isoformat() if hasattr(value, "isoformat") else value


def _tokens(user: User) -> TokenPair:
    return TokenPair(
        access_token=create_access_token(user.id),
        refresh_token=create_refresh_token(user.id, user.token_version),
        must_change_password=user.must_change_password,
    )


_VN_PHONE = re.compile(r"^0\d{9,10}$")  # di động 10 số, máy bàn 11 số (02x)


def valid_vn_phone(phone: str) -> bool:
    return bool(_VN_PHONE.match(phone))


class AuthService:
    def __init__(self, repo: AuthRepository):
        self.repo = repo

    # --- hồ sơ của chính mình (F02, đăng ký nhà bước 1) ---
    def get_profile(self, user: User) -> ProfileOut:
        return ProfileOut(
            display_name=user.display_name, birth_date=user.birth_date, gender=user.gender, phone=user.phone
        )

    def update_profile(self, user: User, data: ProfileUpdate) -> ProfileOut:
        changes = data.model_dump(exclude_unset=True)
        if "display_name" in changes and changes["display_name"] is None:
            raise AppError(422, "Cần nhập họ tên")
        if "phone" in changes:
            if changes["phone"] is None:
                raise AppError(422, "Cần nhập số điện thoại")
            phone = normalize_phone(changes["phone"])
            if not valid_vn_phone(phone):
                raise AppError(422, "Số điện thoại chưa đúng")
            if phone != user.phone and self.repo.find_user_by_login(phone):
                raise AppError(409, "Số này đã có tài khoản khác")
            changes["phone"] = phone
        before = {k: _plain(getattr(user, k)) for k in changes}
        for key, value in changes.items():
            setattr(user, key, value)
        # Ngày sinh, giới tính không ghi giá trị vào nhật ký (dữ liệu cá nhân), chỉ ghi là đã đổi.
        private = {"birth_date", "gender"}
        self.repo.add_audit_log(
            None,
            user.id,
            "update_profile",
            "users",
            user.id,
            before={k: ("…" if k in private else v) for k, v in before.items()},
            after={k: ("…" if k in private else _plain(v)) for k, v in changes.items()},
        )
        self.repo.commit()
        return self.get_profile(user)

    def register(self, data: RegisterRequest) -> TokenPair:
        """FR-AUTH-01: tạo hộ, tài khoản chủ nhà và membership owner.

        TODO(Lợi): gọi subscription_service mở dùng thử 1 tháng gói Tiện lợi (FR-SUB-01) khi hàm đó có.
        """
        phone = normalize_phone(data.phone) if data.phone else None
        email = normalize_login(data.email) if data.email else None
        if self.repo.login_taken(phone, email):
            raise AppError(409, "Số điện thoại hoặc email đã được đăng ký")
        user = self.repo.add_user(
            display_name=data.display_name.strip(), phone=phone, email=email, password_hash=hash_password(data.password)
        )
        household = self.repo.add_household(data.household_name.strip())
        self.repo.add_membership(user.id, household.id, role="owner", can_edit=True)
        self.repo.add_audit_log(household.id, user.id, "register", "households", household.id)
        self.repo.commit()
        return _tokens(user)

    def login(self, data: LoginRequest) -> TokenPair:
        user = next((u for c in login_candidates(data.login) if (u := self.repo.find_user_by_login(c))), None)
        if user is None:
            raise unauthorized(_BAD_LOGIN)
        now = datetime.now(UTC)
        if user.status == "locked":
            raise AppError(403, "Tài khoản đã bị khóa")
        if user.locked_until and user.locked_until > now:
            raise AppError(423, "Đăng nhập sai quá nhiều lần, vui lòng thử lại sau ít phút")
        if not verify_password(data.password, user.password_hash):
            user.failed_login_count += 1
            if user.failed_login_count >= MAX_FAILED_LOGINS:
                user.locked_until = now + timedelta(minutes=LOCK_MINUTES)
                user.failed_login_count = 0
            self.repo.commit()
            raise unauthorized(_BAD_LOGIN)
        user.failed_login_count = 0
        user.locked_until = None
        self.repo.commit()
        return _tokens(user)

    def refresh(self, refresh_token: str) -> TokenPair:
        claims = decode_token(refresh_token, "refresh")
        user = self.repo.get_user(int(claims["sub"])) if claims else None
        if user is None or user.status != "active" or claims["ver"] != user.token_version:
            raise unauthorized()
        return _tokens(user)

    def logout(self, user: User) -> None:
        """Thu hồi mọi refresh token của người dùng."""
        user.token_version += 1
        self.repo.commit()

    def change_password(self, user: User, data: ChangePasswordRequest) -> TokenPair:
        """FR-AUTH-04: đổi mật khẩu, gỡ cờ bắt đổi, thu hồi refresh token cũ."""
        if not verify_password(data.current_password, user.password_hash):
            raise AppError(400, "Mật khẩu hiện tại không đúng")
        if data.new_password == data.current_password:
            raise AppError(400, "Mật khẩu mới phải khác mật khẩu hiện tại")
        user.password_hash = hash_password(data.new_password)
        user.must_change_password = False
        user.token_version += 1
        for m in self.repo.list_memberships(user.id):
            self.repo.add_audit_log(m.household_id, user.id, "change_password", "users", user.id)
        self.repo.commit()
        return _tokens(user)

    def create_family_account(
        self, owner: User, household_id: int, data: CreateFamilyAccountRequest
    ) -> CreatedAccountOut:
        """FR-AUTH-03: chủ nhà cấp tài khoản người nhà. Quyền chủ nhà do dependency kiểm tra."""
        username = normalize_login(data.username)
        if self.repo.login_taken(username):
            raise AppError(409, "Tên đăng nhập đã tồn tại")
        temp = secrets.token_urlsafe(9)
        user = self.repo.add_user(
            username=username,
            display_name=data.display_name.strip(),
            password_hash=hash_password(temp),
            must_change_password=True,
        )
        membership = self.repo.add_membership(user.id, household_id, role="family", can_edit=data.can_edit)
        self.repo.add_audit_log(
            household_id,
            owner.id,
            "create_member",
            "memberships",
            membership.id,
            after={"user_id": user.id, "role": "family", "can_edit": data.can_edit},
        )
        self.repo.commit()
        return CreatedAccountOut(user_id=user.id, username=username, temporary_password=temp)

    def set_can_edit(self, owner: User, household_id: int, user_id: int, can_edit: bool) -> None:
        """Chủ nhà cấp/gỡ quyền sửa của người nhà; ghi audit log (NFR-07)."""
        membership = self.repo.get_membership(user_id, household_id)
        if membership is None:
            raise AppError(404, "Không tìm thấy thành viên")
        if membership.role == "owner":
            raise forbidden("Không đổi quyền của chủ nhà")
        before = {"can_edit": membership.can_edit}
        membership.can_edit = can_edit
        self.repo.add_audit_log(
            household_id,
            owner.id,
            "set_can_edit",
            "memberships",
            membership.id,
            before=before,
            after={"can_edit": can_edit},
        )
        self.repo.commit()
