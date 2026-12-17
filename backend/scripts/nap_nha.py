"""Nạp một nhà thật từ file JSON (lầu, loại phòng, phòng, giá, bảng phí, cài đặt), thay cho việc gõ tay trình thiết lập.

Chạy:  python -m scripts.nap_nha duong/dan/nha.json --phone 09xxxxxxxx
Mật khẩu lấy từ biến NAP_NHA_MAT_KHAU, không có thì hỏi khi chạy (không ghi trong file, không in ra).
File dữ liệu là của từng nhà: KHÔNG commit vào repo. Ô để null = chủ nhà tự nhập sau trong app.

Dạng file (mọi số tiền là đồng):
{
  "ten_nha": "...", "ngay_chot": 3, "han_dong_ngay": 3, "lam_tron": "line",
  "hoan_coc": {"bao_truoc_ngay": 30, "o_toi_thieu_thang": 6, "bao_tre_tru_phan_tram": 50,
               "phi_ly_do_chinh_dang": 200000, "phi_ve_sinh": 200000},
  "don_gia": {"dien_moi_so": 3500, "nuoc_moi_khoi": 20000, "xe_moi_chiec": 50000,
              "rac_moi_phong": 10000, "wifi_moi_phong": null},
  "loai_phong": [{"ten": "Phòng lớn", "gia_goi_y": 3000000, "toi_da_nguoi": 5}],
  "lau": ["Lầu 1", "Lầu 2"],
  "phong": [{"lau": "Lầu 1", "nguoi_o": "Tên", "loai": "Phòng lớn", "gia": 3000000, "coc": 1000000}]
}
Phòng được đặt tên theo người đang ở ("nguoi_o"). Tiền cọc và ngày vào nhập khi bấm "Vào ở" trong app,
vì lượt thuê cần ngày vào thật; script chỉ liệt kê lại để chủ nhà nhập.
"""

import argparse
import getpass
import json
import os
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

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
    FloorIn,
    HouseholdUpdate,
    RoomBulk,
    RoomCategoryIn,
    RoomUpdate,
    StructureBulkIn,
    VehicleTypeIn,
)
from app.schemas.meters import MeterIn, MeterRoomIn
from app.services.auth_service import AuthService
from app.services.fees_service import FeesService
from app.services.households_service import HouseholdsService
from app.services.meters_service import MetersService

OLD_ROUNDING = {"thousand": "total", "line_thousand": "line"}


@dataclass
class KetQua:
    household_id: int
    rooms: dict[str, int]
    can_nhap: list[str] = field(default_factory=list)


def kiem_tra(data: dict) -> None:
    """Báo lỗi dễ hiểu trước khi ghi gì vào DB."""
    floors = data.get("lau") or []
    if len(set(floors)) != len(floors):
        raise ValueError("Tên lầu bị trùng")
    cats = {c["ten"] for c in data.get("loai_phong", [])}
    names: set[str] = set()
    for p in data.get("phong", []):
        name = (p.get("nguoi_o") or "").strip()
        if not name:
            raise ValueError("Có phòng thiếu tên người ở")
        if name in names:
            raise ValueError(f"Tên phòng bị trùng: {name}")
        names.add(name)
        if p.get("lau") not in floors:
            raise ValueError(f"Phòng {name}: lầu '{p.get('lau')}' không có trong danh sách lầu")
        if p.get("loai") and p["loai"] not in cats:
            raise ValueError(f"Phòng {name}: loại '{p['loai']}' không có trong danh sách loại phòng")
    if not names:
        raise ValueError("File không có phòng nào")


def nap_nha(db: Session, data: dict, phone: str, password: str, start: date | None = None) -> KetQua:
    kiem_tra(data)
    start = start or date.today().replace(day=1)
    auth = AuthRepository(db)
    AuthService(auth).register(
        RegisterRequest(household_name=data["ten_nha"], display_name="Chủ nhà", phone=phone, password=password)
    )
    user = auth.find_user_by_login(phone)
    uid = user.id
    hid = auth.list_memberships(uid)[0].household_id
    houses_repo = HouseholdsRepository(db)
    houses = HouseholdsService(houses_repo)
    fees = FeesService(FeesRepository(db), houses_repo)
    meters = MetersService(MetersRepository(db), houses_repo)
    can_nhap: list[str] = []

    hc = data.get("hoan_coc") or {}
    settings = {
        "closing_day": data.get("ngay_chot"),
        "due_days": data.get("han_dong_ngay"),
        # file cũ dùng tên cách làm tròn trước bản 1.1
        "rounding": OLD_ROUNDING.get(data.get("lam_tron"), data.get("lam_tron")),
        "refund_notice_days": hc.get("bao_truoc_ngay"),
        "refund_min_stay_months": hc.get("o_toi_thieu_thang"),
        "no_notice_penalty_percent": hc.get("bao_tre_tru_phan_tram"),
        "justified_exit_fee": hc.get("phi_ly_do_chinh_dang"),
        "move_out_cleaning_fee": hc.get("phi_ve_sinh"),
    }
    houses.update_settings(hid, uid, HouseholdUpdate(**{k: v for k, v in settings.items() if v is not None}))

    cat_ids = {
        c["ten"]: houses.create_room_category(
            hid, uid, RoomCategoryIn(name=c["ten"], max_people=c.get("toi_da_nguoi"), suggested_rent=c.get("gia_goi_y"))
        ).id
        for c in data.get("loai_phong", [])
    }

    rooms_of: dict[str, list[dict]] = {f: [] for f in data["lau"]}
    for p in data["phong"]:
        rooms_of[p["lau"]].append(p)
    filled = [f for f in data["lau"] if rooms_of[f]]
    houses.bulk_structure(
        hid,
        uid,
        StructureBulkIn(
            buildings=[
                BuildingBulk(
                    floors=[
                        FloorBulk(name=f, rooms=[RoomBulk(code=p["nguoi_o"].strip()) for p in rooms_of[f]])
                        for f in filled
                    ]
                )
            ]
        ),
    )
    for f in data["lau"]:
        if not rooms_of[f]:
            houses.create_floor(hid, FloorIn(name=f))
    rooms = {r.code: r.id for r in houses.get_structure(hid).rooms}

    for p in data["phong"]:
        name = p["nguoi_o"].strip()
        if p.get("loai"):
            houses.update_room(hid, uid, rooms[name], RoomUpdate(category_id=cat_ids[p["loai"]]))
        else:
            can_nhap.append(f"Phòng {name}: chọn loại phòng")

    def fee(**kw):
        return fees.create_template(hid, uid, FeeTemplateIn(effective_from=start, **kw))

    rent = fee(name="Tiền phòng", calc_method="per_room", is_rent=True, prorate=True)
    for p in data["phong"]:
        name = p["nguoi_o"].strip()
        if p.get("gia") is None:
            can_nhap.append(f"Phòng {name}: giá phòng")
            continue
        fees.set_prices(hid, uid, rent.id, PriceIn(unit_price=p["gia"], effective_from=start, room_ids=[rooms[name]]))

    gia = data.get("don_gia") or {}
    fee(name="Điện", calc_method="meter", meter_type="electric", unit_price=gia.get("dien_moi_so"))
    fee(name="Nước", calc_method="meter", meter_type="water", unit_price=gia.get("nuoc_moi_khoi"))
    if gia.get("rac_moi_phong") is not None:
        fee(name="Rác", calc_method="per_room", prorate=True, unit_price=gia["rac_moi_phong"])
    if gia.get("wifi_moi_phong") is not None:
        fee(name="Wifi", calc_method="per_room", prorate=True, unit_price=gia["wifi_moi_phong"])
    else:
        can_nhap.append("Bảng phí: tiền wifi (nếu có)")
    fee(name="Giữ xe", calc_method="per_vehicle", prorate=True)
    if gia.get("xe_moi_chiec") is not None:
        houses.create_vehicle_type(hid, uid, VehicleTypeIn(name="Xe máy", monthly_price=gia["xe_moi_chiec"]))
    for key, label in (("dien_moi_so", "giá điện"), ("nuoc_moi_khoi", "giá nước"), ("xe_moi_chiec", "giá giữ xe")):
        if gia.get(key) is None:
            can_nhap.append(f"Bảng phí: {label}")

    for name, room_id in rooms.items():
        for kind, label in (("electric", "Điện"), ("water", "Nước")):
            meters.create_meter(
                hid, uid, MeterIn(name=f"{label} {name}", meter_type=kind, rooms=[MeterRoomIn(room_id=room_id)])
            )

    for p in data["phong"]:
        coc = f"cọc {p['coc']:,}đ".replace(",", ".") if p.get("coc") is not None else "cọc chưa có"
        can_nhap.append(f"Phòng {p['nguoi_o'].strip()}: bấm Vào ở, nhập ngày vào, số người, {coc}")
    houses.complete_setup(hid, uid)
    return KetQua(household_id=hid, rooms=rooms, can_nhap=can_nhap)


def main() -> None:
    from app.core.database import SessionLocal
    from app.core.errors import AppError

    ap = argparse.ArgumentParser(description="Nạp một nhà từ file JSON")
    ap.add_argument("file", type=Path)
    ap.add_argument("--phone", required=True, help="Số điện thoại đăng nhập của chủ nhà")
    args = ap.parse_args()
    data = json.loads(args.file.read_text(encoding="utf-8"))
    password = os.environ.get("NAP_NHA_MAT_KHAU") or getpass.getpass("Mật khẩu cho chủ nhà: ")
    with SessionLocal() as db:
        try:
            kq = nap_nha(db, data, args.phone, password)
        except (AppError, ValueError) as exc:
            db.rollback()
            raise SystemExit(f"Không nạp được: {getattr(exc, 'message', exc)}") from exc
    print(f"Đã nạp hộ #{kq.household_id} với {len(kq.rooms)} phòng. Đăng nhập bằng {args.phone}.")
    print("Chủ nhà còn cần nhập trong app:")
    for line in kq.can_nhap:
        print(f"  - {line}")


if __name__ == "__main__":
    main()
