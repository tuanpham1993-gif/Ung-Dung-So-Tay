"""Thiết lập nhà: dãy, lầu, phòng, bảng phí, đồng hồ, loại xe, chu kỳ.

Yêu cầu: FR-SET-01..09, BR-02, BR-13, BR-16, BR-17, BR-19. Phụ trách: Tuấn.
"""

from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

Day = Field(default=None, ge=1, le=31)
RoomType = Literal["rental", "family", "vacant", "inactive"]


class HouseholdOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    closing_day: int | None
    pending_closing_day: int | None = None
    pending_closing_from: date | None = None
    due_days: int | None
    reminder_day: int | None
    utility_bill_reminder_day: int | None
    prepaid_refund_mode: Literal["refund_by_days", "no_refund"]
    rounding: Literal["none", "total", "line"]
    refund_notice_days: int | None
    refund_min_stay_months: int | None
    move_out_cleaning_fee: int
    no_notice_penalty_percent: int | None
    justified_exit_fee: int
    utility_variance_mode: Literal["owner_bears", "split_by_usage"]
    bank_code: str | None
    bank_account_no: str | None
    bank_account_name: str | None
    electricity_max_unit_price: int | None
    setup_completed: bool
    house_kind: Literal["multi_floor", "row_house", "whole_house", "mini_apartment"] | None = None
    address_line: str | None = None
    province_code: str | None = None
    province_name: str | None = None
    ward_code: str | None = None
    ward_name: str | None = None


class HouseholdUpdate(BaseModel):
    """Chỉ các trường được gửi mới đổi; gửi null để xóa giá trị (với trường cho phép trống)."""

    name: str | None = Field(default=None, min_length=1, max_length=200)
    closing_day: int | None = Day
    due_days: int | None = Field(default=None, ge=0, le=60)
    reminder_day: int | None = Day
    utility_bill_reminder_day: int | None = Day
    prepaid_refund_mode: Literal["refund_by_days", "no_refund"] | None = None
    rounding: Literal["none", "total", "line"] | None = None
    refund_notice_days: int | None = Field(default=None, ge=0, le=365)
    refund_min_stay_months: int | None = Field(default=None, ge=0, le=120)
    move_out_cleaning_fee: int | None = Field(default=None, ge=0, le=100_000_000)
    no_notice_penalty_percent: int | None = Field(default=None, ge=0, le=100)
    justified_exit_fee: int | None = Field(default=None, ge=0, le=100_000_000)
    utility_variance_mode: Literal["owner_bears", "split_by_usage"] | None = None
    bank_code: str | None = Field(default=None, max_length=20)
    bank_account_no: str | None = Field(default=None, max_length=30)
    bank_account_name: str | None = Field(default=None, max_length=200)
    electricity_max_unit_price: int | None = Field(default=None, ge=0)

    @model_validator(mode="after")
    def _not_null_for_required(self):
        for field in (
            "name",
            "prepaid_refund_mode",
            "rounding",
            "utility_variance_mode",
            "move_out_cleaning_fee",
            "justified_exit_fee",
        ):
            if field in self.model_fields_set and getattr(self, field) is None:
                raise ValueError(f"{field} không được để trống")
        return self


class BuildingIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)

    @field_validator("name")
    @classmethod
    def _strip(cls, v: str) -> str:
        return v.strip()


class BuildingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    sort_order: int


class FloorIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    building_id: int | None = None


class FloorUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    sort_order: int | None = None


class FloorOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    building_id: int | None
    name: str
    sort_order: int


class RoomCategoryIn(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    max_people: int | None = Field(default=None, ge=1, le=50)
    suggested_rent: int | None = Field(default=None, ge=0, le=1_000_000_000)


class RoomCategoryUpdate(BaseModel):
    """Chỉ trường được gửi mới đổi; gửi null cho max_people/suggested_rent để bỏ giới hạn/giá gợi ý."""

    name: str | None = Field(default=None, min_length=1, max_length=50)
    max_people: int | None = Field(default=None, ge=1, le=50)
    suggested_rent: int | None = Field(default=None, ge=0, le=1_000_000_000)
    sort_order: int | None = None


class RoomCategoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    max_people: int | None
    suggested_rent: int | None
    sort_order: int


class RoomIn(BaseModel):
    code: str = Field(min_length=1, max_length=50)
    type: RoomType = "rental"
    building_id: int | None = None
    floor_id: int | None = None
    category_id: int | None = None


class RoomUpdate(BaseModel):
    code: str | None = Field(default=None, min_length=1, max_length=50)
    type: RoomType | None = None
    floor_id: int | None = None
    building_id: int | None = None
    sort_order: int | None = None
    category_id: int | None = None  # gửi null để bỏ loại phòng


class RoomOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    building_id: int | None
    floor_id: int | None
    code: str
    type: RoomType
    sort_order: int
    category_id: int | None = None


class StructureOut(BaseModel):
    buildings: list[BuildingOut]
    floors: list[FloorOut]
    rooms: list[RoomOut]


class RoomBulk(BaseModel):
    code: str = Field(min_length=1, max_length=50)
    type: RoomType = "rental"
    category_id: int | None = None  # vd loại "Mặt bằng" cho tầng trệt


class FloorBulk(BaseModel):
    name: str | None = Field(default=None, max_length=100)  # None: không có cấp lầu
    rooms: list[RoomBulk] = Field(min_length=1, max_length=50)


class BuildingBulk(BaseModel):
    name: str | None = Field(default=None, max_length=100)  # None: không có cấp dãy
    floors: list[FloorBulk] = Field(min_length=1, max_length=31)  # 30 lầu + tầng trệt


class StructureBulkIn(BaseModel):
    """Bước dựng nhà: app sinh sẵn tên, chủ nhà sửa, rồi gửi cả cây một lần."""

    buildings: list[BuildingBulk] = Field(min_length=1, max_length=20)


class VehicleTypeIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    monthly_price: int = Field(ge=0)


class VehicleTypeUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    monthly_price: int | None = Field(default=None, ge=0)
    active: bool | None = None
    sort_order: int | None = None


class VehicleTypeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    monthly_price: int
    sort_order: int
    active: bool


class HouseRegistrationIn(BaseModel):
    """Đăng ký nhà (F02, 16/12/2026): kiểu nhà và địa chỉ nhà cho thuê. Tên tỉnh, phường lấy từ danh mục theo mã.

    house_kind bỏ trống = giữ kiểu đang có (bước 1 lưu địa chỉ trước, bước 2 mới chọn kiểu nhà).
    """

    house_kind: Literal["multi_floor", "row_house", "whole_house", "mini_apartment"] | None = None
    address_line: str = Field(min_length=1, max_length=200)
    province_code: str = Field(min_length=1, max_length=10)
    ward_code: str = Field(min_length=1, max_length=10)

    @field_validator("address_line")
    @classmethod
    def _strip(cls, v: str) -> str:
        v = " ".join(v.split())
        if not v:
            raise ValueError("Cần nhập số nhà, tên đường")
        return v


class HouseRegistrationOut(BaseModel):
    household: HouseholdOut
    warnings: list[str] = []


class AdminUnitOut(BaseModel):
    code: str
    name: str
