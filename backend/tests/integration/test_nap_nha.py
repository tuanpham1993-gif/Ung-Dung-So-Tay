"""Nạp một nhà từ file JSON (scripts/nap_nha.py): tên phòng theo người ở, lầu trống, loại phòng, giá riêng, ô để trống."""

from datetime import date

import pytest

from scripts.nap_nha import kiem_tra, nap_nha
from tests.integration.conftest import bearer

H = "/api/v1/households/current"
PW = "mat-khau-thu-123"


def du_lieu():
    return {
        "ten_nha": "Nhà thử",
        "ngay_chot": 3,
        "kieu_thu": "prepaid",
        "lam_tron": "line_thousand",
        "hoan_coc": {
            "bao_truoc_ngay": 30,
            "o_toi_thieu_thang": 6,
            "bao_tre_tru_phan_tram": 50,
            "phi_ly_do_chinh_dang": 200_000,
            "phi_ve_sinh": 200_000,
        },
        "don_gia": {
            "dien_moi_so": 3_500,
            "nuoc_moi_khoi": 20_000,
            "xe_moi_chiec": 50_000,
            "rac_moi_phong": 10_000,
            "wifi_moi_phong": None,
        },
        "loai_phong": [
            {"ten": "Phòng lớn", "gia_goi_y": 3_000_000, "toi_da_nguoi": 5},
            {"ten": "Phòng nhỏ", "gia_goi_y": 1_600_000, "toi_da_nguoi": 2},
        ],
        "lau": ["Lầu 1", "Lầu 2", "Lầu 3"],
        "phong": [
            {"lau": "Lầu 1", "nguoi_o": "An", "loai": "Phòng lớn", "gia": 3_000_000, "coc": 1_000_000},
            {"lau": "Lầu 1", "nguoi_o": "Bình", "loai": "Phòng nhỏ", "gia": 1_400_000, "coc": None},
            {"lau": "Lầu 2", "nguoi_o": "Chi", "loai": None, "gia": 1_600_000, "coc": None},
        ],
    }


def test_nap_nha_tu_file(pg_client, session_factory):
    with session_factory() as db:
        kq = nap_nha(db, du_lieu(), "0911000111", PW, start=date(2026, 12, 1))
    assert set(kq.rooms) == {"An", "Bình", "Chi"}
    assert "Phòng Chi: chọn loại phòng" in kq.can_nhap
    assert "Bảng phí: tiền wifi (nếu có)" in kq.can_nhap
    assert "Phòng An: bấm Vào ở, nhập ngày vào, số người, cọc 1.000.000đ" in kq.can_nhap

    token = pg_client.post("/api/v1/auth/login", json={"login": "0911000111", "password": PW}).json()
    h = bearer(token["access_token"])
    house = pg_client.get(H, headers=h).json()
    assert (house["closing_day"], house["collect_mode"], house["rounding"]) == (3, "prepaid", "line_thousand")
    assert (house["no_notice_penalty_percent"], house["justified_exit_fee"]) == (50, 200_000)
    assert house["setup_completed"] is True

    st = pg_client.get(f"{H}/structure", headers=h).json()
    assert [f["name"] for f in st["floors"]] == ["Lầu 1", "Lầu 2", "Lầu 3"]  # Lầu 3 trống vẫn có
    cats = {c["id"]: c["name"] for c in pg_client.get(f"{H}/room-categories", headers=h).json()}
    by_name = {r["code"]: r for r in st["rooms"]}
    assert cats[by_name["An"]["category_id"]] == "Phòng lớn"
    assert by_name["Chi"]["category_id"] is None

    room = by_name["Bình"]["id"]
    preview = pg_client.post(
        "/api/v1/setup/preview-invoice",
        headers=h,
        json={"room_id": room, "period": "2026-12-01", "electric_units": 10, "water_units": 2, "people": 1},
    ).json()
    lines = {line["name"]: line["amount"] for line in preview["lines"]}
    assert lines["Tiền phòng"] == 1_400_000
    assert (lines["Điện"], lines["Nước"], lines["Rác"]) == (35_000, 40_000, 10_000)


@pytest.mark.parametrize(
    "sua, loi",
    [
        (lambda d: d["phong"].append(dict(d["phong"][0])), "trùng"),
        (lambda d: d["phong"][0].update(lau="Lầu 9"), "không có trong danh sách lầu"),
        (lambda d: d["phong"][0].update(loai="Phòng VIP"), "không có trong danh sách loại phòng"),
        (lambda d: d["phong"][0].update(nguoi_o=" "), "thiếu tên"),
    ],
)
def test_file_sai_bao_loi_truoc_khi_ghi(sua, loi):
    d = du_lieu()
    sua(d)
    with pytest.raises(ValueError, match=loi):
        kiem_tra(d)
