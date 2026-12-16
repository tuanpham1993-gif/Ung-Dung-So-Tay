"""Nhận người thuê vào ở trên Postgres thật (FR-ROOM-02, BR-08, BR-16)."""

from datetime import date

from tests.integration.conftest import bearer
from tests.integration.test_meters import H, make_rooms

T = "/api/v1/tenancies"


def setup_house(c, h):
    rooms = make_rooms(c, h, 3)
    c.patch(f"{H}/rooms/{rooms['P3']}", headers=h, json={"type": "family"})
    scooter = c.post(f"{H}/vehicle-types", headers=h, json={"name": "Xe tay ga", "monthly_price": 200000}).json()
    return rooms, scooter


def check_in(c, h, room_id, **extra):
    body = {
        "room_id": room_id,
        "display_name": "Long",
        "people_count": 2,
        "start_date": "2026-12-10",
        "deposit": 2800000,
        **extra,
    }
    return c.post(T, headers=h, json=body)


def test_nhan_nguoi_thue_vao_o_kem_xe(pg_client, new_owner):
    h, _ = new_owner()
    rooms, scooter = setup_house(pg_client, h)
    res = check_in(
        pg_client,
        h,
        rooms["P1"],
        phone=" 0900000001 ",
        vehicles=[{"vehicle_type_id": scooter["id"], "plate": "59A1-12345"}, {"vehicle_type_id": scooter["id"]}],
    )
    assert res.status_code == 201, res.text
    body = res.json()
    assert body["deposit"] == 2800000 and body["phone"] == "0900000001" and body["end_date"] is None
    assert len(body["vehicles"]) == 2 and body["vehicles"][0]["plate"] == "59A1-12345"
    assert [t["id"] for t in pg_client.get(T, headers=h).json()] == [body["id"]]


def test_phong_dang_co_nguoi_khong_nhan_them(pg_client, new_owner):
    h, _ = new_owner()
    rooms, _ = setup_house(pg_client, h)
    assert check_in(pg_client, h, rooms["P1"]).status_code == 201
    assert check_in(pg_client, h, rooms["P1"], display_name="Khác").status_code == 409


def test_chi_phong_cho_thue_moi_co_luot_thue(pg_client, new_owner):
    h, _ = new_owner()
    rooms, _ = setup_house(pg_client, h)
    res = check_in(pg_client, h, rooms["P3"])  # P3 là phòng người nhà (BR-08)
    assert res.status_code == 400


def test_loai_xe_khong_ton_tai_hoac_da_ngung(pg_client, new_owner):
    h, _ = new_owner()
    rooms, scooter = setup_house(pg_client, h)
    assert check_in(pg_client, h, rooms["P1"], vehicles=[{"vehicle_type_id": 9999}]).status_code == 404
    pg_client.patch(f"{H}/vehicle-types/{scooter['id']}", headers=h, json={"active": False})
    assert check_in(pg_client, h, rooms["P1"], vehicles=[{"vehicle_type_id": scooter["id"]}]).status_code == 400


def test_sua_thong_tin_va_xe(pg_client, new_owner):
    h, _ = new_owner()
    rooms, scooter = setup_house(pg_client, h)
    tid = check_in(pg_client, h, rooms["P1"]).json()["id"]
    up = pg_client.patch(
        f"{T}/{tid}", headers=h, json={"display_name": "Long B", "people_count": 3, "deposit": 3000000, "phone": None}
    )
    assert up.status_code == 200 and up.json()["people_count"] == 3 and up.json()["deposit"] == 3000000
    added = pg_client.post(f"{T}/{tid}/vehicles", headers=h, json={"vehicle_type_id": scooter["id"]})
    assert added.status_code == 201 and len(added.json()["vehicles"]) == 1
    vid = added.json()["vehicles"][0]["id"]
    removed = pg_client.delete(f"{T}/{tid}/vehicles/{vid}", headers=h)
    assert removed.status_code == 200 and removed.json()["vehicles"] == []
    assert pg_client.delete(f"{T}/{tid}/vehicles/{vid}", headers=h).status_code == 404  # đã gỡ


def test_ho_khac_khong_thay_luot_thue(pg_client, new_owner):
    a, _ = new_owner("A")
    b, _ = new_owner("B")
    rooms, _ = setup_house(pg_client, a)
    tid = check_in(pg_client, a, rooms["P1"]).json()["id"]
    assert pg_client.get(f"{T}/{tid}", headers=b).status_code == 404
    assert pg_client.patch(f"{T}/{tid}", headers=b, json={"people_count": 5}).status_code == 404
    assert pg_client.get(T, headers=b).json() == []
    assert check_in(pg_client, b, rooms["P2"]).status_code == 404  # phòng của hộ khác


def test_nguoi_nha_khong_co_quyen_sua_khong_nhan_duoc_nguoi_thue(pg_client, new_owner):
    h, hid = new_owner()
    rooms, _ = setup_house(pg_client, h)
    created = pg_client.post(
        "/api/v1/auth/members", headers=h, json={"username": "em.gai", "display_name": "Em", "can_edit": False}
    ).json()
    tokens = pg_client.post(
        "/api/v1/auth/login", json={"login": "em.gai", "password": created["temporary_password"]}
    ).json()
    changed = pg_client.post(
        "/api/v1/auth/change-password",
        headers=bearer(tokens["access_token"], hid),
        json={"current_password": created["temporary_password"], "new_password": "mat-khau-moi-1"},
    ).json()
    viewer = bearer(changed["access_token"], hid)
    assert check_in(pg_client, viewer, rooms["P1"]).status_code == 403
    assert pg_client.get(T, headers=viewer).status_code == 200


def test_diem_noi_cho_hoa_don_theo_ky(pg_client, new_owner, session_factory):
    from app.repositories.households_repository import HouseholdsRepository
    from app.repositories.tenancies_repository import TenanciesRepository
    from app.services.tenancies_service import TenanciesService

    h, hid = new_owner()
    rooms, _ = setup_house(pg_client, h)
    check_in(pg_client, h, rooms["P1"])  # vào ở 10/12/2026
    db = session_factory()
    svc = TenanciesService(TenanciesRepository(db), HouseholdsRepository(db))
    assert svc.get_active_tenancy(hid, rooms["P1"]).display_name == "Long"
    assert svc.get_active_tenancy(hid, rooms["P2"]) is None
    assert svc.get_tenancy_for_period(hid, rooms["P1"], date(2026, 12, 1), date(2026, 12, 31)) is not None
    assert svc.get_tenancy_for_period(hid, rooms["P1"], date(2026, 11, 1), date(2026, 11, 30)) is None  # chưa vào ở
    db.close()
