"""Kỳ theo tháng lịch, nhập chỉ số (BR-01), hóa đơn điện lực (BR-14) trên Postgres thật."""

from sqlalchemy import select

from app.models import AuditLog
from tests.integration.conftest import bearer
from tests.integration.test_meters import H, M, make_rooms

B = "/api/v1/billing/periods"


def house(c, h, closing_day=3):
    rooms = make_rooms(c, h, 2)
    if closing_day:
        c.patch(H, headers=h, json={"closing_day": closing_day})
    meter = c.post(
        M,
        headers=h,
        json={
            "name": "Điện P1",
            "meter_type": "electric",
            "initial_reading": 1200,
            "rooms": [{"room_id": rooms["P1"]}],
        },
    ).json()
    return rooms, meter


def put_reading(c, h, y, m, meter_id, reading, read_on="2026-11-03", **extra):
    return c.put(f"{B}/{y}/{m}/readings/{meter_id}", headers=h, json={"reading": reading, "read_on": read_on, **extra})


def test_ky_la_thang_lich(pg_client, new_owner):
    h, _ = new_owner()
    house(pg_client, h)
    p = pg_client.get(f"{B}/2026/11", headers=h)
    assert p.status_code == 200, p.text
    assert (p.json()["start_date"], p.json()["end_date"]) == ("2026-11-01", "2026-11-30")
    assert pg_client.get(f"{B}/2026/11", headers=h).json()["id"] == p.json()["id"]  # gọi lại không tạo trùng
    assert pg_client.get(f"{B}/2026/13", headers=h).status_code == 422


def test_lan_chot_dau_tien_ghi_ngay_chot_cua_ho(pg_client, new_owner):
    h, _ = new_owner()
    _, meter = house(pg_client, h, closing_day=None)
    assert pg_client.get(H, headers=h).json()["closing_day"] is None
    assert put_reading(pg_client, h, 2026, 11, meter["id"], 1292, read_on="2026-11-10").status_code == 200
    assert pg_client.get(H, headers=h).json()["closing_day"] == 10  # BR-27
    assert put_reading(pg_client, h, 2026, 11, meter["id"], 1292, read_on="2026-11-12").status_code == 200
    assert pg_client.get(H, headers=h).json()["closing_day"] == 10  # không ghi đè


def test_nhap_chi_so_lay_chi_so_cu_tu_ky_truoc(pg_client, new_owner):
    h, _ = new_owner()
    _, meter = house(pg_client, h)
    rows = pg_client.get(f"{B}/2026/11/readings", headers=h).json()
    assert rows[0]["previous_reading"] == 1200 and rows[0]["reading"] is None
    res = put_reading(pg_client, h, 2026, 11, meter["id"], 1292)
    assert res.status_code == 200, res.text
    assert (res.json()["previous_reading"], res.json()["usage"]) == (1200, 92)
    # sửa lại cùng kỳ: không tạo bản ghi thứ hai
    assert put_reading(pg_client, h, 2026, 11, meter["id"], 1295).json()["usage"] == 95
    nxt = pg_client.get(f"{B}/2026/12/readings", headers=h).json()
    assert nxt[0]["previous_reading"] == 1295


def test_chi_so_nho_hon_phai_khai_thay_dong_ho(pg_client, new_owner):
    h, _ = new_owner()
    _, meter = house(pg_client, h)
    res = put_reading(pg_client, h, 2026, 11, meter["id"], 50)
    assert res.status_code == 422 and "thay đồng hồ" in res.json()["detail"]
    half = put_reading(pg_client, h, 2026, 11, meter["id"], 50, replacement_reason="Hỏng")
    assert half.status_code == 422
    ok = put_reading(
        pg_client,
        h,
        2026,
        11,
        meter["id"],
        50,
        replacement_reason="Đồng hồ cũ hỏng",
        old_meter_end=1240,
        new_meter_start=0,
    )
    assert ok.status_code == 200, ok.text
    assert ok.json()["usage"] == 40 + 50


def test_khong_sua_ky_truoc_khi_ky_sau_da_co_chi_so(pg_client, new_owner):
    h, _ = new_owner()
    _, meter = house(pg_client, h)
    put_reading(pg_client, h, 2026, 10, meter["id"], 1250, read_on="2026-10-03")
    put_reading(pg_client, h, 2026, 11, meter["id"], 1300)
    assert put_reading(pg_client, h, 2026, 10, meter["id"], 1260, read_on="2026-10-03").status_code == 409


def test_ngay_ghi_va_so_sai(pg_client, new_owner):
    h, _ = new_owner()
    _, meter = house(pg_client, h)
    assert put_reading(pg_client, h, 2026, 11, meter["id"], 1300, read_on="2026-10-01").status_code == 422
    assert put_reading(pg_client, h, 2026, 11, meter["id"], 1300, read_on="2026-12-01").status_code == 422
    assert put_reading(pg_client, h, 2026, 11, meter["id"], 1300, read_on="2099-01-01").status_code == 422
    assert put_reading(pg_client, h, 2026, 11, meter["id"], -1).status_code == 422
    assert put_reading(pg_client, h, 2026, 11, 999999, 1300).status_code == 404


def test_hoa_don_dien_luc_va_don_gia_binh_quan(pg_client, new_owner, session_factory):
    h, hid = new_owner()
    house(pg_client, h)
    url = f"{B}/2026/11/utility-bills"
    res = pg_client.put(url, headers=h, json={"total_amount": 1000000, "total_kwh": 400})
    assert res.status_code == 200, res.text
    assert res.json()["average_unit_price"] == 2500
    again = pg_client.put(url, headers=h, json={"total_amount": 1200000, "total_kwh": 400})
    assert again.json()["id"] == res.json()["id"] and again.json()["average_unit_price"] == 3000
    assert len(pg_client.get(url, headers=h).json()) == 1
    assert pg_client.put(url, headers=h, json={"total_amount": 1000, "total_kwh": 0}).status_code == 422
    with session_factory() as db:
        logs = db.scalars(
            select(AuditLog).where(AuditLog.household_id == hid, AuditLog.action == "save_utility_bill")
        ).all()
        assert len(logs) == 2


def test_hoa_don_dien_luc_chi_gan_dong_ho_dien(pg_client, new_owner):
    h, _ = new_owner()
    rooms, _ = house(pg_client, h)
    water = pg_client.post(
        M, headers=h, json={"name": "Nước P1", "meter_type": "water", "rooms": [{"room_id": rooms["P1"]}]}
    ).json()
    res = pg_client.put(
        f"{B}/2026/11/utility-bills", headers=h, json={"meter_id": water["id"], "total_amount": 1, "total_kwh": 1}
    )
    assert res.status_code == 422


def test_ho_khac_va_nguoi_chi_xem(pg_client, new_owner):
    a, hid = new_owner("A")
    b, _ = new_owner("B")
    _, meter = house(pg_client, a)
    assert put_reading(pg_client, b, 2026, 11, meter["id"], 1300).status_code in (404, 409)
    assert pg_client.get(f"{B}/2026/11/readings", headers=b).status_code in (200, 409)
    created = pg_client.post(
        "/api/v1/auth/members", headers=a, json={"username": "em.cs", "display_name": "Em", "can_edit": False}
    ).json()
    tokens = pg_client.post(
        "/api/v1/auth/login", json={"login": "em.cs", "password": created["temporary_password"]}
    ).json()
    changed = pg_client.post(
        "/api/v1/auth/change-password",
        headers=bearer(tokens["access_token"], hid),
        json={"current_password": created["temporary_password"], "new_password": "mat-khau-moi-1"},
    ).json()
    viewer = bearer(changed["access_token"], hid)
    assert pg_client.get(f"{B}/2026/11/readings", headers=viewer).status_code == 200
    assert put_reading(pg_client, viewer, 2026, 11, meter["id"], 1300).status_code == 403
