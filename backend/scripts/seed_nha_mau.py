"""Nạp dữ liệu mẫu để demo và nghiệm thu (SRS mục 7): nhà mẫu và một nhà khác hẳn.

Phụ trách: Tuấn. Chạy: python -m scripts.seed_nha_mau   (cần DATABASE_URL và DB đã `alembic upgrade head`)
Đây là DỮ LIỆU, không phải code nghiệp vụ: không dùng giá trị ở đây trong app/.
Hai nhà được dựng bằng đúng các service thiết lập như người dùng thật, không sửa schema hay code.
"""

from datetime import date

from sqlalchemy.orm import Session

from app.repositories.auth_repository import AuthRepository
from app.repositories.fees_repository import FeesRepository
from app.repositories.households_repository import HouseholdsRepository
from app.repositories.meters_repository import MetersRepository
from app.schemas.auth import RegisterRequest
from app.schemas.fees import FeeTemplateIn, PriceIn
from app.schemas.households import (
    BuildingBulk,
    FloorBulk,
    HouseholdUpdate,
    RoomBulk,
    StructureBulkIn,
    VehicleTypeIn,
)
from app.schemas.meters import MeterIn, MeterRoomIn
from app.services.auth_service import AuthService
from app.services.fees_service import FeesService
from app.services.households_service import HouseholdsService
from app.services.meters_service import MetersService

DEMO_PASSWORD = "demo-12345678"
FIRST_PERIOD = date(2026, 1, 1)


class _Services:
    def __init__(self, db: Session, household_name: str, phone: str):
        tokens_user = AuthService(AuthRepository(db))
        tokens_user.register(
            RegisterRequest(
                household_name=household_name, display_name="Chủ nhà mẫu", phone=phone, password=DEMO_PASSWORD
            )
        )
        user = AuthRepository(db).find_user_by_login(phone)
        self.user_id = user.id
        self.hid = AuthRepository(db).list_memberships(user.id)[0].household_id
        houses = HouseholdsRepository(db)
        self.houses = HouseholdsService(houses)
        self.fees = FeesService(FeesRepository(db), houses)
        self.meters = MetersService(MetersRepository(db), houses)

    def fee(self, **kw):
        return self.fees.create_template(self.hid, self.user_id, FeeTemplateIn(effective_from=FIRST_PERIOD, **kw))

    def rooms_by_code(self) -> dict[str, int]:
        return {r.code: r.id for r in self.houses.get_structure(self.hid).rooms}


def seed_nha_mau(db: Session, phone: str = "0900000001") -> int:
    """Nhà mẫu: 4 lầu, 10 phòng (8 cho thuê; P8, P10 là phòng người nhà dùng chung đồng hồ với nhà)."""
    s = _Services(db, "Nhà mẫu", phone)
    s.houses.update_settings(
        s.hid,
        s.user_id,
        HouseholdUpdate(
            utility_bill_reminder_day=28,
            refund_notice_days=30,
            refund_min_stay_months=6,
            rounding="none",
            utility_variance_mode="owner_bears",
        ),
    )
    layout = {"Lầu 1": ["P1", "P2", "P3"], "Lầu 2": ["P4", "P5", "P6"], "Lầu 3": ["P7", "P8"], "Lầu 4": ["P9", "P10"]}
    s.houses.bulk_structure(
        s.hid,
        s.user_id,
        StructureBulkIn(
            buildings=[
                BuildingBulk(
                    floors=[
                        FloorBulk(
                            name=floor,
                            rooms=[RoomBulk(code=c, type="family" if c in ("P8", "P10") else "rental") for c in codes],
                        )
                        for floor, codes in layout.items()
                    ]
                )
            ]
        ),
    )
    rooms = s.rooms_by_code()

    rent = s.fee(name="Tiền phòng", calc_method="per_room", is_rent=True, prorate=True, unit_price=2_000_000)
    own_rent = {
        "P1": 2_000_000,
        "P2": 1_400_000,
        "P3": 2_800_000,
        "P4": 2_500_000,
        "P5": 1_800_000,
        "P6": 3_000_000,
        "P7": 2_200_000,
        "P9": 1_600_000,
    }
    for code, price in own_rent.items():
        s.fees.set_prices(
            s.hid, s.user_id, rent.id, PriceIn(unit_price=price, effective_from=FIRST_PERIOD, room_ids=[rooms[code]])
        )
    s.fee(name="Điện", calc_method="meter", meter_type="electric", unit_price=3_500)
    s.fee(name="Nước", calc_method="meter", meter_type="water", unit_price=20_000)
    s.fee(name="Wifi", calc_method="per_room", prorate=True, unit_price=50_000)
    s.fee(name="Rác", calc_method="per_room", prorate=True, unit_price=20_000)
    s.fee(name="Giữ xe", calc_method="per_vehicle", prorate=True)
    s.houses.create_vehicle_type(s.hid, s.user_id, VehicleTypeIn(name="Xe máy", monthly_price=200_000))

    for code in own_rent:
        s.meters.create_meter(
            s.hid,
            s.user_id,
            MeterIn(name=f"Điện {code}", meter_type="electric", rooms=[MeterRoomIn(room_id=rooms[code])]),
        )
        s.meters.create_meter(
            s.hid, s.user_id, MeterIn(name=f"Nước {code}", meter_type="water", rooms=[MeterRoomIn(room_id=rooms[code])])
        )
    for kind, label in (("electric", "Điện"), ("water", "Nước")):
        s.meters.create_meter(
            s.hid,
            s.user_id,
            MeterIn(
                name=f"{label} chung (nhà, P8, P10)",
                meter_type=kind,
                kind="shared",
                split_method="equal",
                rooms=[MeterRoomIn(room_id=rooms["P8"]), MeterRoomIn(room_id=rooms["P10"])],
            ),
        )
    s.houses.complete_setup(s.hid, s.user_id)
    return s.hid


def seed_day_tro(db: Session, phone: str = "0900000002") -> int:
    """Nhà khác hẳn: dãy trọ 1 tầng, 12 phòng, không đồng hồ nước (nước 100.000đ/người), điện chia theo hóa đơn."""
    s = _Services(db, "Dãy trọ một tầng", phone)
    s.houses.update_settings(
        s.hid,
        s.user_id,
        HouseholdUpdate(closing_day=1, due_day=5, reminder_day=3, rounding="thousand", collect_mode="prepaid"),
    )
    s.houses.bulk_structure(
        s.hid,
        s.user_id,
        StructureBulkIn(
            buildings=[BuildingBulk(floors=[FloorBulk(rooms=[RoomBulk(code=f"R{i}") for i in range(1, 13)])])]
        ),
    )
    rooms = s.rooms_by_code()
    s.fee(name="Tiền phòng", calc_method="per_room", is_rent=True, prorate=True, unit_price=1_500_000)
    s.fee(name="Điện", calc_method="utility_bill_split", meter_type="electric")
    s.fee(name="Nước", calc_method="per_person", prorate=True, unit_price=100_000)
    s.fee(name="Rác", calc_method="per_room", unit_price=30_000)
    s.fee(name="Giữ xe", calc_method="per_vehicle", prorate=True)
    s.houses.create_vehicle_type(s.hid, s.user_id, VehicleTypeIn(name="Xe máy", monthly_price=100_000))
    for code, room_id in rooms.items():
        s.meters.create_meter(
            s.hid,
            s.user_id,
            MeterIn(
                name=f"Điện {code}",
                meter_type="electric",
                pricing_mode="utility_bill",
                rooms=[MeterRoomIn(room_id=room_id)],
            ),
        )
    s.houses.complete_setup(s.hid, s.user_id)
    return s.hid


def main() -> None:
    from app.core.database import SessionLocal
    from app.core.errors import AppError

    with SessionLocal() as db:
        for seed in (seed_nha_mau, seed_day_tro):
            try:
                print(f"{seed.__name__}: hộ #{seed(db)}")
            except AppError as exc:
                db.rollback()
                msg = f"Không nạp được {seed.__name__}: {exc.message} (có thể đã nạp dữ liệu mẫu rồi)"
                raise SystemExit(msg) from exc
    print(f"Đăng nhập: 0900000001 hoặc 0900000002, mật khẩu {DEMO_PASSWORD}")


if __name__ == "__main__":
    main()
