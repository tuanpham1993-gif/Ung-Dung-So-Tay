"""Loại phòng chọn từ danh sách (vd nhà anh Tuấn: Phòng lớn tối đa 5 người, Phòng nhỏ và Phòng ban công 2 người)."""

from tests.integration.conftest import bearer
from tests.integration.test_meters import H
from tests.integration.test_tenancies import T, check_in, setup_house

C = f"{H}/room-categories"


def add(c, h, name, max_people=None, rent=None):
    return c.post(C, headers=h, json={"name": name, "max_people": max_people, "suggested_rent": rent})


def test_tao_sua_xoa_loai_phong_va_gan_cho_phong(pg_client, new_owner):
    h, _ = new_owner()
    rooms, _ = setup_house(pg_client, h)
    big = add(pg_client, h, "Phòng lớn", 5, 3_000_000)
    assert big.status_code == 201, big.text
    small = add(pg_client, h, " Phòng nhỏ ", 2, 1_600_000).json()
    assert small["name"] == "Phòng nhỏ"
    assert add(pg_client, h, "Phòng lớn").status_code == 409
    assert add(pg_client, h, "x", 0).status_code == 422
    assert add(pg_client, h, "x", 3, -1).status_code == 422
    assert [x["name"] for x in pg_client.get(C, headers=h).json()] == ["Phòng lớn", "Phòng nhỏ"]

    res = pg_client.patch(f"{H}/rooms/{rooms['P1']}", headers=h, json={"category_id": small["id"]})
    assert res.status_code == 200 and res.json()["category_id"] == small["id"]
    assert pg_client.patch(f"{H}/rooms/{rooms['P2']}", headers=h, json={"category_id": 999999}).status_code == 422

    upd = pg_client.patch(f"{C}/{small['id']}", headers=h, json={"suggested_rent": None, "max_people": 3})
    assert (upd.json()["suggested_rent"], upd.json()["max_people"]) == (None, 3)
    assert pg_client.delete(f"{C}/{small['id']}", headers=h).status_code == 409  # P1 còn dùng
    pg_client.patch(f"{H}/rooms/{rooms['P1']}", headers=h, json={"category_id": None})
    assert pg_client.delete(f"{C}/{small['id']}", headers=h).status_code == 204


def test_nhan_nguoi_thue_qua_so_nguoi_cua_loai_phong(pg_client, new_owner):
    h, _ = new_owner()
    rooms, _ = setup_house(pg_client, h)
    small = add(pg_client, h, "Phòng nhỏ", 2).json()
    pg_client.patch(f"{H}/rooms/{rooms['P1']}", headers=h, json={"category_id": small["id"]})
    res = check_in(pg_client, h, rooms["P1"], people_count=3)
    assert res.status_code == 422 and "tối đa 2 người" in res.json()["detail"]
    t = check_in(pg_client, h, rooms["P1"], people_count=2).json()
    assert pg_client.patch(f"{T}/{t['id']}", headers=h, json={"people_count": 3}).status_code == 422
    assert pg_client.patch(f"{T}/{t['id']}", headers=h, json={"people_count": 1}).status_code == 200


def test_ho_khac_va_chua_dang_nhap(pg_client, new_owner):
    a, _ = new_owner("A")
    b, _ = new_owner("B")
    rooms_b, _ = setup_house(pg_client, b)
    cat = add(pg_client, a, "Phòng lớn", 5).json()
    assert pg_client.get(C, headers=b).json() == []
    assert pg_client.patch(f"{C}/{cat['id']}", headers=b, json={"name": "x"}).status_code == 404
    assert pg_client.delete(f"{C}/{cat['id']}", headers=b).status_code == 404
    # hộ B không gắn được loại phòng của hộ A
    assert pg_client.patch(f"{H}/rooms/{rooms_b['P1']}", headers=b, json={"category_id": cat["id"]}).status_code == 422
    assert pg_client.get(C).status_code == 401
    assert pg_client.post(C, json={"name": "x"}).status_code == 401


def test_nguoi_nha_chi_xem_khong_sua_duoc(pg_client, new_owner):
    h, hid = new_owner()
    add(pg_client, h, "Phòng lớn", 5)
    created = pg_client.post(
        "/api/v1/auth/members", headers=h, json={"username": "em.xem", "display_name": "Em", "can_edit": False}
    ).json()
    tokens = pg_client.post(
        "/api/v1/auth/login", json={"login": "em.xem", "password": created["temporary_password"]}
    ).json()
    changed = pg_client.post(
        "/api/v1/auth/change-password",
        headers=bearer(tokens["access_token"], hid),
        json={"current_password": created["temporary_password"], "new_password": "mat-khau-moi-1"},
    ).json()
    viewer = bearer(changed["access_token"], hid)
    assert len(pg_client.get(C, headers=viewer).json()) == 1
    assert add(pg_client, viewer, "Phòng nhỏ", 2).status_code == 403
