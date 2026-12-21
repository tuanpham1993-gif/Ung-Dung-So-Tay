"""Bảng: households, users, memberships. Căn cứ SRS mục 5, FR-AUTH, FR-SET-07, NFR-04."""

from datetime import date, datetime

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    SmallInteger,
    String,
    UniqueConstraint,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin


class Household(TimestampMixin, Base):
    """Một gia đình dùng app. Mọi cài đặt chu kỳ do hộ tự khai báo, không có giá trị mặc định của nhà nào."""

    __tablename__ = "households"
    __table_args__ = (
        CheckConstraint("closing_day BETWEEN 1 AND 31", name="ck_households_closing_day"),
        CheckConstraint("pending_closing_day BETWEEN 1 AND 31", name="ck_households_pending_closing_day"),
        CheckConstraint(
            "(pending_closing_day IS NULL) = (pending_closing_from IS NULL)", name="ck_households_pending_closing_pair"
        ),
        CheckConstraint("due_days BETWEEN 0 AND 60", name="ck_households_due_days"),
        CheckConstraint("reminder_day BETWEEN 1 AND 31", name="ck_households_reminder_day"),
        CheckConstraint("utility_bill_reminder_day BETWEEN 1 AND 31", name="ck_households_utility_reminder_day"),
        CheckConstraint(
            "prepaid_refund_mode IN ('refund_by_days', 'no_refund')", name="ck_households_prepaid_refund_mode"
        ),
        CheckConstraint("rounding IN ('none', 'total', 'line')", name="ck_households_rounding"),
        CheckConstraint(
            "utility_variance_mode IN ('owner_bears', 'split_by_usage')", name="ck_households_variance_mode"
        ),
        CheckConstraint("refund_notice_days >= 0", name="ck_households_refund_notice_days"),
        CheckConstraint("refund_min_stay_months >= 0", name="ck_households_refund_min_stay"),
        CheckConstraint("electricity_max_unit_price >= 0", name="ck_households_electricity_max"),
        CheckConstraint("move_out_cleaning_fee >= 0", name="ck_households_cleaning_fee"),
        CheckConstraint("no_notice_penalty_percent BETWEEN 0 AND 100", name="ck_households_no_notice_penalty"),
        CheckConstraint("justified_exit_fee >= 0", name="ck_households_justified_exit_fee"),
        CheckConstraint(
            "house_kind IS NULL OR house_kind IN ('multi_floor', 'row_house', 'whole_house', 'mini_apartment')",
            name="ck_households_house_kind",
        ),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    name: Mapped[str] = mapped_column(String(200))
    # Đăng ký nhà (F02, 16/12/2026): kiểu nhà và địa chỉ nhà cho thuê theo danh mục hành chính từ 1/7/2025.
    house_kind: Mapped[str | None] = mapped_column(String(20))
    address_line: Mapped[str | None] = mapped_column(String(200))
    province_code: Mapped[str | None] = mapped_column(String(10))
    province_name: Mapped[str | None] = mapped_column(String(100))
    ward_code: Mapped[str | None] = mapped_column(String(10))
    ward_name: Mapped[str | None] = mapped_column(String(100))
    # Địa chỉ đã chuẩn hóa (bỏ dấu, chữ "số", dấu câu) + mã phường + mã tỉnh, để phát hiện nhà trùng.
    address_key: Mapped[str | None] = mapped_column(String(300), index=True)
    # Chu kỳ thu tiền (FR-SET-07, BR-11): NULL = chưa cài.
    closing_day: Mapped[int | None] = mapped_column(SmallInteger)
    # Đề nghị đổi ngày chốt khi kỳ đang có hóa đơn đã gửi (BR-27): áp dụng từ pending_closing_from, chủ nhà xác nhận.
    pending_closing_day: Mapped[int | None] = mapped_column(SmallInteger)
    pending_closing_from: Mapped[date | None] = mapped_column(Date)
    due_days: Mapped[int | None] = mapped_column(SmallInteger)  # hạn đóng: số ngày sau khi gửi hóa đơn
    reminder_day: Mapped[int | None] = mapped_column(SmallInteger)
    utility_bill_reminder_day: Mapped[int | None] = mapped_column(SmallInteger)
    # Trả phòng giữa tháng đã thu trước tiền phòng: hoàn theo ngày chưa ở hay không hoàn.
    prepaid_refund_mode: Mapped[str] = mapped_column(String(20), server_default="refund_by_days")
    rounding: Mapped[str] = mapped_column(String(20), server_default="none")  # BR-18
    # Điều kiện hoàn cọc (BR-20): NULL = chưa cài.
    refund_notice_days: Mapped[int | None] = mapped_column(SmallInteger)
    refund_min_stay_months: Mapped[int | None] = mapped_column(SmallInteger)
    # Phí vệ sinh khi trả phòng (đồng), miễn nếu trả phòng sạch như ban đầu. 0 = không thu.
    move_out_cleaning_fee: Mapped[int] = mapped_column(BigInteger, server_default="0")
    # Ở đủ tháng nhưng không báo trước đủ ngày: trừ % cọc, phần còn lại vẫn hoàn. NULL = mất hết cọc.
    no_notice_penalty_percent: Mapped[int | None] = mapped_column(SmallInteger)
    # Có lý do chính đáng (chủ nhà du di): chỉ thu phí này (vd phí môi giới tìm người mới).
    justified_exit_fee: Mapped[int] = mapped_column(BigInteger, server_default="0")
    # Phần điện chênh lệch (BR-21): mặc định chủ nhà chịu.
    utility_variance_mode: Mapped[str] = mapped_column(String(20), server_default="owner_bears")
    # Tài khoản nhận tiền phòng.
    bank_code: Mapped[str | None] = mapped_column(String(20))
    bank_account_no: Mapped[str | None] = mapped_column(String(30))
    bank_account_name: Mapped[str | None] = mapped_column(String(200))
    # Mức đơn giá điện tối đa theo hướng dẫn điện lực, chỉ để cảnh báo (BR-09). NULL = chưa khai báo.
    electricity_max_unit_price: Mapped[int | None] = mapped_column(BigInteger)
    # Thời điểm hoàn tất trình thiết lập 5 bước (FR-SET-01). NULL = chưa thiết lập.
    setup_completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class User(TimestampMixin, Base):
    """Tài khoản đăng nhập; một người có thể thuộc nhiều hộ. Không có household_id (ngoại lệ có chủ ý)."""

    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint("status IN ('active', 'locked')", name="ck_users_status"),
        CheckConstraint("username IS NOT NULL OR phone IS NOT NULL OR email IS NOT NULL", name="ck_users_login_id"),
        CheckConstraint("failed_login_count >= 0", name="ck_users_failed_login_count"),
        CheckConstraint("gender IS NULL OR gender IN ('male', 'female', 'other')", name="ck_users_gender"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    username: Mapped[str | None] = mapped_column(String(100), unique=True)  # tài khoản phòng, vd p1.long
    phone: Mapped[str | None] = mapped_column(String(20), unique=True)
    email: Mapped[str | None] = mapped_column(String(255), unique=True)
    display_name: Mapped[str] = mapped_column(String(200))
    # Hồ sơ chủ nhà (F02): không bắt buộc, chỉ chính người đó xem.
    birth_date: Mapped[date | None] = mapped_column(Date)
    gender: Mapped[str | None] = mapped_column(String(10))
    password_hash: Mapped[str] = mapped_column(String(255))
    status: Mapped[str] = mapped_column(String(20), server_default="active")
    is_system_admin: Mapped[bool] = mapped_column(Boolean, server_default=text("false"))
    must_change_password: Mapped[bool] = mapped_column(Boolean, server_default=text("false"))  # FR-AUTH-04
    # Khóa tạm sau 5 lần đăng nhập sai (NFR-04).
    failed_login_count: Mapped[int] = mapped_column(SmallInteger, server_default="0")
    locked_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    # Tăng lên để thu hồi mọi refresh token của người dùng (đăng xuất, đổi mật khẩu, khóa tài khoản).
    token_version: Mapped[int] = mapped_column(Integer, server_default="0")


class Membership(TimestampMixin, Base):
    """Chủ nhà / người nhà của một hộ. Tài khoản người thuê gắn qua tenancies, không nằm ở đây."""

    __tablename__ = "memberships"
    __table_args__ = (
        UniqueConstraint("user_id", "household_id", name="uq_memberships_user_household"),
        CheckConstraint("role IN ('owner', 'family')", name="ck_memberships_role"),
        Index("ix_memberships_household_id", "household_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    household_id: Mapped[int] = mapped_column(ForeignKey("households.id"))
    role: Mapped[str] = mapped_column(String(20))
    can_edit: Mapped[bool] = mapped_column(Boolean, server_default=text("false"))
