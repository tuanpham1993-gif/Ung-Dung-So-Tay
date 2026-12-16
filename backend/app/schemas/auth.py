"""Đăng ký, đăng nhập, cấp và khóa tài khoản.

Yêu cầu: FR-AUTH-01..05. Phụ trách: Tuấn.
"""

from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

MIN_PASSWORD_LENGTH = 8


class RegisterRequest(BaseModel):
    household_name: str = Field(min_length=1, max_length=200)
    display_name: str = Field(min_length=1, max_length=200)
    phone: str | None = Field(default=None, max_length=20)
    email: str | None = Field(default=None, max_length=255)
    password: str = Field(min_length=MIN_PASSWORD_LENGTH, max_length=128)

    @model_validator(mode="after")
    def _need_phone_or_email(self):
        if not (self.phone or self.email):
            raise ValueError("Cần số điện thoại hoặc email")
        return self


class LoginRequest(BaseModel):
    login: str = Field(min_length=1, max_length=255)  # tên đăng nhập, số điện thoại hoặc email
    password: str = Field(min_length=1, max_length=128)


class RefreshRequest(BaseModel):
    refresh_token: str


class ChangePasswordRequest(BaseModel):
    current_password: str = Field(min_length=1, max_length=128)
    new_password: str = Field(min_length=MIN_PASSWORD_LENGTH, max_length=128)


class CreateFamilyAccountRequest(BaseModel):
    username: str = Field(min_length=3, max_length=100, pattern=r"^[a-zA-Z0-9._-]+$")
    display_name: str = Field(min_length=1, max_length=200)
    can_edit: bool = False


class TokenPair(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    must_change_password: bool


class MembershipOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    household_id: int
    role: str
    can_edit: bool


class MeOut(BaseModel):
    id: int
    display_name: str
    username: str | None
    phone: str | None
    email: str | None
    is_system_admin: bool
    must_change_password: bool
    memberships: list[MembershipOut]


class CreatedAccountOut(BaseModel):
    user_id: int
    username: str
    temporary_password: str  # chỉ hiện một lần


class ProfileOut(BaseModel):
    """Hồ sơ của chính người đăng nhập (F02). Ngày sinh, giới tính chỉ người đó xem."""

    display_name: str
    birth_date: date | None
    gender: Literal["male", "female", "other"] | None
    phone: str | None


class ProfileUpdate(BaseModel):
    """Chỉ trường được gửi mới đổi; gửi null cho ngày sinh, giới tính để xóa."""

    display_name: str | None = Field(default=None, min_length=1, max_length=100)
    birth_date: date | None = None
    gender: Literal["male", "female", "other"] | None = None
    phone: str | None = Field(default=None, min_length=1, max_length=20)

    @field_validator("display_name")
    @classmethod
    def _name(cls, v: str | None) -> str | None:
        if v is None:
            return v
        v = " ".join(v.split())
        if not v or not any(c.isalpha() for c in v):
            raise ValueError("Họ tên chưa hợp lệ")
        return v

    @field_validator("birth_date")
    @classmethod
    def _birth(cls, v: date | None) -> date | None:
        if v is not None and not (date(1900, 1, 1) <= v <= date.today()):
            raise ValueError("Ngày sinh chưa đúng")
        return v
