"""Khóa so trùng địa chỉ và tìm không dấu (F02, đăng ký nhà)."""

import pytest

from app.services.dia_gioi import address_key, fold


@pytest.mark.parametrize(
    "line",
    ["12 Nguyễn Trãi", "số 12 nguyen trai", "Số 12  Nguyễn Trãi.", "SỐ NHÀ 12, NGUYỄN TRÃI", " 12 nguyễn   trãi "],
)
def test_cung_mot_dia_chi_go_khac_nhau_ra_cung_khoa(line):
    assert address_key(line, "79", "26740") == address_key("12 Nguyễn Trãi", "79", "26740")


def test_khac_phuong_hoac_khac_so_nha_la_khac_khoa():
    base = address_key("12 Nguyễn Trãi", "79", "26740")
    assert address_key("12 Nguyễn Trãi", "79", "26743") != base
    assert address_key("12/3 Nguyễn Trãi", "79", "26740") != base
    assert address_key("21 Nguyễn Trãi", "79", "26740") != base


def test_bo_dau_tieng_viet():
    assert fold("Phường Bến Thành") == "phuong ben thanh"
    assert fold("Đống Đa") == "dong da"


def test_real_catalog_has_34_provinces_and_3321_wards():
    import json

    from app.services.dia_gioi import DATA_FILE

    data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    provinces = data["provinces"]
    wards = [w for p in provinces for w in p["wards"]]
    assert len(provinces) == 34
    assert len(wards) == 3321
    assert len({p["code"] for p in provinces}) == 34
    assert len({w["code"] for w in wards}) == 3321
    assert all(p["wards"] for p in provinces)
