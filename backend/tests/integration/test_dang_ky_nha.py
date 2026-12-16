"""Đăng ký nhà (F02, 16/12/2026): hồ sơ chủ nhà, kiểu nhà, địa chỉ theo danh mục 34 tỉnh, chống trùng địa chỉ."""

from datetime import date, timedelta
from pathlib import Path

import pytest
from sqlalchemy import select

from app.models import AuditLog, Household, Membership, User
from app.services import dia_gioi
from tests.integration.conftest import PWD, bearer

PROFILE = "/api/v1/auth/me/profile"
H = "/api/v1/households/current"
REG = f"{H}/registration"
MAU = Path(__file__).resolve().parent.parent / "fixtures" / "dia_gioi_mau.json"


@pytest.fixture(autouse=True)
def danh_muc_mau(monkeypatch):
    monkeypatch.setattr(dia_gioi, "DATA_FILE", MAU)
    dia_gioi._catalog.cache_clear()
    yield
    dia_gioi._catalog.cache_clear()


def reg(c, h, line="12 Nguyễn Trãi", kind="multi_floor", province="79", ward="26740"):
    body = {"address_line": line, "province_code": province, "ward_code": ward}
    if kind is not None:
        body["house_kind"] = kind
    return c.put(REG, headers=h, json=body)


def second_house_of(session_factory, hid, name="Nhà thứ hai"):
    """Cho chủ của hộ hid thêm một nhà nữa (chưa có màn tạo nhà thứ hai). Trả về id nhà mới."""
    with session_factory() as db:
        owner = db.scalars(select(Membership).where(Membership.household_id == hid)).first()
        house = Household(name=name)
        db.add(house)
        db.flush()
        db.add(Membership(user_id=owner.user_id, household_id=house.id, role="owner", can_edit=True))
        db.commit()
        return house.id


# --- hồ sơ chủ nhà ---
def test_xem_va_sua_ho_so(pg_client, new_owner):
    h, _ = new_owner()
    assert pg_client.get(PROFILE, headers=h).json()["display_name"] == "Chu"
    res = pg_client.patch(
        PROFILE,
        headers=h,
        json={
            "display_name": "  Phạm  Văn Tuấn ",
            "birth_date": "1990-05-02",
            "gender": "male",
            "phone": "+84 901 234 567",
        },
    )
    assert res.status_code == 200, res.text
    body = res.json()
    assert body == {
        "display_name": "Phạm Văn Tuấn",
        "birth_date": "1990-05-02",
        "gender": "male",
        "phone": "0901234567",
    }
    # đăng nhập bằng số mới được
    assert pg_client.post("/api/v1/auth/login", json={"login": "0901 234 567", "password": PWD}).status_code == 200
    # xóa ngày sinh, giới tính
    cleared = pg_client.patch(PROFILE, headers=h, json={"birth_date": None, "gender": None}).json()
    assert (cleared["birth_date"], cleared["gender"]) == (None, None)


@pytest.mark.parametrize(
    "payload",
    [
        {"display_name": "   "},
        {"display_name": "12345"},
        {"display_name": None},
        {"display_name": "x" * 101},
        {"birth_date": (date.today() + timedelta(days=1)).isoformat()},
        {"birth_date": "1899-12-31"},
        {"birth_date": "2000-02-31"},
        {"gender": "nam"},
        {"phone": "12345"},
        {"phone": "0901abc567"},
        {"phone": None},
    ],
)
def test_ho_so_sai_bao_loi(pg_client, new_owner, payload):
    h, _ = new_owner()
    assert pg_client.patch(PROFILE, headers=h, json=payload).status_code == 422


def test_so_dien_thoai_da_co_nguoi_dung(pg_client, new_owner):
    a, _ = new_owner("A")
    b, _ = new_owner("B")
    pg_client.patch(PROFILE, headers=a, json={"phone": "0911222333"})
    res = pg_client.patch(PROFILE, headers=b, json={"phone": "0911.222.333"})
    assert res.status_code == 409 and "tài khoản khác" in res.json()["detail"]


def test_ho_so_khong_ghi_ngay_sinh_vao_nhat_ky(pg_client, new_owner, session_factory):
    h, _ = new_owner()
    pg_client.patch(PROFILE, headers=h, json={"birth_date": "1990-05-02", "gender": "female"})
    with session_factory() as db:
        log = db.scalars(select(AuditLog).where(AuditLog.action == "update_profile")).all()[-1]
        assert "1990" not in str(log.after_value) and "female" not in str(log.after_value)


def test_ho_so_can_dang_nhap(pg_client):
    assert pg_client.get(PROFILE).status_code == 401
    assert pg_client.patch(PROFILE, json={"gender": "male"}).status_code == 401


# --- danh mục địa giới ---
def test_danh_muc_tinh_va_phuong(pg_client, new_owner):
    h, _ = new_owner()
    provinces = pg_client.get("/api/v1/admin-units/provinces", headers=h).json()
    assert [p["code"] for p in provinces] == ["79", "01"]
    wards = pg_client.get("/api/v1/admin-units/provinces/79/wards", headers=h).json()
    assert {"code": "26743", "name": "Phường Bến Thành"} in wards
    assert pg_client.get("/api/v1/admin-units/provinces/99/wards", headers=h).status_code == 404
    assert pg_client.get("/api/v1/admin-units/provinces").status_code == 401


# --- kiểu nhà, địa chỉ ---
def test_dang_ky_nha_luu_ten_theo_danh_muc(pg_client, new_owner):
    h, _ = new_owner()
    res = reg(pg_client, h, line="  12   Nguyễn Trãi ")
    assert res.status_code == 200, res.text
    house = res.json()["household"]
    assert house["house_kind"] == "multi_floor" and house["address_line"] == "12 Nguyễn Trãi"
    assert (house["province_name"], house["ward_name"]) == ("Thành phố Hồ Chí Minh", "Phường Sài Gòn")
    assert pg_client.get(H, headers=h).json()["ward_code"] == "26740"
    assert res.json()["warnings"] == []


@pytest.mark.parametrize(
    "kwargs, code",
    [
        ({"kind": "whole_house"}, 422),
        ({"kind": "mini_apartment"}, 422),
        ({"kind": "castle"}, 422),
        ({"line": "   "}, 422),
        ({"line": "x" * 201}, 422),
        ({"province": "99"}, 422),
        ({"ward": "00004"}, 422),  # phường của Hà Nội, không thuộc TP.HCM
    ],
)
def test_dang_ky_nha_du_lieu_sai(pg_client, new_owner, kwargs, code):
    h, _ = new_owner()
    assert reg(pg_client, h, **kwargs).status_code == code


def test_cung_chu_cung_dia_chi_bi_chan_ke_ca_go_khac(pg_client, new_owner, session_factory):
    h, hid = new_owner("Nhà Gò Vấp")
    assert reg(pg_client, h).status_code == 200
    hid2 = second_house_of(session_factory, hid, "Nhà Gò Vấp")
    h2 = {**h, "X-Household-Id": str(hid2)}
    res = reg(pg_client, h2, line="Số 12, nguyen trai.")
    assert res.status_code == 409 and "địa chỉ này" in res.json()["detail"]
    # khác phường là nhà khác; trùng tên thì chỉ nhắc
    ok = reg(pg_client, h2, ward="26743")
    assert ok.status_code == 200 and ok.json()["warnings"]


def test_hai_chu_khac_nhau_cung_dia_chi_van_cho_nhung_ghi_nhat_ky(pg_client, new_owner, session_factory):
    a, _ = new_owner("A")
    b, hid_b = new_owner("B")
    assert reg(pg_client, a).status_code == 200
    assert reg(pg_client, b).status_code == 200
    with session_factory() as db:
        log = db.scalars(
            select(AuditLog).where(AuditLog.action == "register_house", AuditLog.household_id == hid_b)
        ).one()
        assert log.after_value["duplicate_address_other_owner"] is True


def test_doi_kieu_nha_khi_da_co_phong_bi_chan(pg_client, new_owner):
    h, _ = new_owner()
    reg(pg_client, h)
    pg_client.post(
        f"{H}/structure/bulk",
        headers=h,
        json={"buildings": [{"floors": [{"name": "Lầu 1", "rooms": [{"code": "P1"}]}]}]},
    )
    assert reg(pg_client, h, kind="row_house").status_code == 409
    assert reg(pg_client, h, line="14 Nguyễn Trãi").status_code == 200  # cùng kiểu, sửa địa chỉ vẫn được


def test_chi_chu_nha_dang_ky_duoc(pg_client, new_owner):
    h, hid = new_owner()
    created = pg_client.post(
        "/api/v1/auth/members", headers=h, json={"username": "em.sua", "display_name": "Em", "can_edit": True}
    ).json()
    tokens = pg_client.post(
        "/api/v1/auth/login", json={"login": "em.sua", "password": created["temporary_password"]}
    ).json()
    changed = pg_client.post(
        "/api/v1/auth/change-password",
        headers=bearer(tokens["access_token"], hid),
        json={"current_password": created["temporary_password"], "new_password": "mat-khau-moi-1"},
    ).json()
    family = bearer(changed["access_token"], hid)
    assert reg(pg_client, family).status_code == 403
    assert reg(pg_client, {}).status_code == 401


def test_ho_khac_khong_sua_duoc_nha_cua_minh(pg_client, new_owner):
    a, hid_a = new_owner("A")
    b, _ = new_owner("B")
    assert reg(pg_client, {**b, "X-Household-Id": str(hid_a)}).status_code in (403, 404)


def test_buoc_1_luu_dia_chi_truoc_buoc_2_moi_chon_kieu(pg_client, new_owner):
    h, _ = new_owner()
    first = reg(pg_client, h, kind=None).json()["household"]
    assert first["house_kind"] is None and first["ward_name"] == "Phường Sài Gòn"
    second = reg(pg_client, h, kind="row_house").json()["household"]
    assert second["house_kind"] == "row_house"
    assert reg(pg_client, h, kind=None).json()["household"]["house_kind"] == "row_house"  # bỏ trống = giữ


# --- dựng nhà: tầng trệt mặt bằng, giới hạn ---
def test_tang_tret_mat_bang_gan_loai_phong(pg_client, new_owner):
    h, _ = new_owner()
    cat = pg_client.post(f"{H}/room-categories", headers=h, json={"name": "Mặt bằng"}).json()
    res = pg_client.post(
        f"{H}/structure/bulk",
        headers=h,
        json={
            "buildings": [
                {
                    "floors": [
                        {"name": "Tầng trệt", "rooms": [{"code": "Mặt bằng", "category_id": cat["id"]}]},
                        {"name": "Lầu 1", "rooms": [{"code": "P1"}, {"code": "P2"}]},
                    ]
                }
            ]
        },
    )
    assert res.status_code == 201, res.text
    rooms = {r["code"]: r for r in res.json()["rooms"]}
    assert rooms["Mặt bằng"]["category_id"] == cat["id"] and rooms["P1"]["category_id"] is None
    # bấm Tạo nhà lần hai: phòng đã có
    again = pg_client.post(
        f"{H}/structure/bulk",
        headers=h,
        json={"buildings": [{"floors": [{"name": "Lầu 1", "rooms": [{"code": "P1"}]}]}]},
    )
    assert again.status_code == 409


def test_dung_nha_vuot_gioi_han_hoac_loai_phong_ho_khac(pg_client, new_owner):
    a, _ = new_owner("A")
    b, _ = new_owner("B")
    too_many = {"buildings": [{"floors": [{"name": "Lầu 1", "rooms": [{"code": f"P{i}"} for i in range(51)]}]}]}
    assert pg_client.post(f"{H}/structure/bulk", headers=a, json=too_many).status_code == 422
    floors = [{"name": f"Lầu {i}", "rooms": [{"code": f"P{i}"}]} for i in range(32)]
    assert pg_client.post(f"{H}/structure/bulk", headers=a, json={"buildings": [{"floors": floors}]}).status_code == 422
    cat_b = pg_client.post(f"{H}/room-categories", headers=b, json={"name": "Mặt bằng"}).json()
    res = pg_client.post(
        f"{H}/structure/bulk",
        headers=a,
        json={"buildings": [{"floors": [{"name": "Trệt", "rooms": [{"code": "MB", "category_id": cat_b["id"]}]}]}]},
    )
    assert res.status_code == 422


def test_user_model_luu_ngay_sinh(session_factory, pg_client, new_owner):
    h, _ = new_owner()
    pg_client.patch(PROFILE, headers=h, json={"birth_date": "1990-05-02"})
    with session_factory() as db:
        assert db.scalars(select(User).where(User.birth_date == date(1990, 5, 2))).first() is not None
