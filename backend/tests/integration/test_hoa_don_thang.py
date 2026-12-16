"""Lập, xem, gửi, điều chỉnh hóa đơn tháng trên nhà mẫu (FR-ROOM-04, BR-03, BR-04, BR-08, BR-14, BR-15, BR-21).

Nhà mẫu + cài như nhà anh Tuấn: chốt ngày 3, thu trước. Kỳ 11/2026 = 03/11 → 02/12, lập ngày 03/12.
"""

import time

from scripts.seed_nha_mau import seed_nha_mau
from tests.integration.conftest import bearer
from tests.integration.test_seed_va_xem_truoc import login, rooms_of

H = "/api/v1/households/current"
B = "/api/v1/billing"
T = "/api/v1/tenancies"
NOV = f"{B}/periods/2026/11"


def setup(c, session_factory, collect_mode="prepaid", **settings):
    with session_factory() as db:
        hid = seed_nha_mau(db)
    h = login(c, "0900000001")
    c.patch(H, headers=h, json={"closing_day": 3, "due_day": 10, "collect_mode": collect_mode, **settings})
    rooms = rooms_of(c, h)
    moto = next(v for v in c.get(f"{H}/vehicle-types", headers=h).json() if v["name"] == "Xe máy")
    tenancies = {}
    for code, room in rooms.items():
        if room["type"] != "rental":
            continue
        body = {"room_id": room["id"], "display_name": f"Khách {code}", "people_count": 2, "start_date": "2026-06-01"}
        if code == "P3":
            body["vehicles"] = [{"vehicle_type_id": moto["id"]}, {"vehicle_type_id": moto["id"]}]
        tenancies[code] = c.post(T, headers=h, json=body).json()
    return h, hid, rooms, tenancies


def enter_readings(c, h, period_url=NOV, skip=()):
    for row in c.get(f"{period_url}/readings", headers=h).json():
        if row["meter_name"] in skip:
            continue
        usage = {"Điện P3": 92, "Nước P3": 5}.get(row["meter_name"], 10)
        res = c.put(
            f"{period_url}/readings/{row['meter_id']}",
            headers=h,
            json={"reading": row["previous_reading"] + usage, "read_on": "2026-12-03"},
        )
        assert res.status_code == 200, res.text


def by_room(result):
    return {inv["room_code"]: inv for inv in result["invoices"]}


def test_nghiem_thu_hoa_don_P3_ra_3692000(pg_client, session_factory):
    h, _, _, _ = setup(pg_client, session_factory)
    enter_readings(pg_client, h)
    started = time.perf_counter()
    res = pg_client.post(f"{NOV}/invoices/generate", headers=h)
    elapsed = time.perf_counter() - started
    assert res.status_code == 200, res.text
    assert elapsed < 3, f"NFR-01: lập hóa đơn mất {elapsed:.2f}s"
    invoices = by_room(res.json())
    assert set(invoices) == {"P1", "P2", "P3", "P4", "P5", "P6", "P7", "P9"}  # P8, P10 là phòng người nhà (BR-08)
    p3 = invoices["P3"]
    assert p3["total"] == 3_692_000 and p3["warnings"] == [] and p3["status"] == "draft"
    lines = {ln["label"]: ln["amount"] for ln in p3["lines"]}
    assert lines["Tiền phòng"] == 2_800_000 and lines["Điện"] == 322_000 and lines["Giữ xe – Xe máy"] == 400_000
    assert p3["due_date"] == "2026-12-10"


def test_bam_lap_lai_khong_sinh_trung_va_cap_nhat_nhap(pg_client, session_factory):
    h, _, _, _ = setup(pg_client, session_factory)
    enter_readings(pg_client, h)
    first = by_room(pg_client.post(f"{NOV}/invoices/generate", headers=h).json())
    again = by_room(pg_client.post(f"{NOV}/invoices/generate", headers=h).json())
    assert first["P3"]["id"] == again["P3"]["id"]
    assert len(pg_client.get(f"{NOV}/invoices", headers=h).json()) == 8


def test_thieu_chi_so_thi_giu_nhap_va_khong_gui_duoc(pg_client, session_factory):
    h, _, _, _ = setup(pg_client, session_factory)
    enter_readings(pg_client, h, skip=("Điện P1",))
    invoices = by_room(pg_client.post(f"{NOV}/invoices/generate", headers=h).json())
    assert "Chưa nhập chỉ số" in invoices["P1"]["warnings"][0]
    res = pg_client.post(f"{B}/invoices/{invoices['P1']['id']}/send", headers=h)
    assert res.status_code == 409 and "Chưa nhập chỉ số" in res.json()["detail"]
    sent = pg_client.post(f"{NOV}/invoices/send", headers=h).json()
    assert len(sent["sent"]) == 7 and [i["room_code"] for i in sent["not_ready"]] == ["P1"]


def test_da_gui_thi_khong_lap_lai_va_khong_sua_chi_so(pg_client, session_factory):
    h, _, _, _ = setup(pg_client, session_factory)
    enter_readings(pg_client, h)
    p3 = by_room(pg_client.post(f"{NOV}/invoices/generate", headers=h).json())["P3"]
    assert pg_client.post(f"{B}/invoices/{p3['id']}/send", headers=h).json()["status"] == "sent"
    assert pg_client.post(f"{B}/invoices/{p3['id']}/send", headers=h).status_code == 409  # bấm 2 lần
    again = pg_client.post(f"{NOV}/invoices/generate", headers=h).json()
    assert "P3" in [s["room_code"] for s in again["skipped"]]
    row = pg_client.get(f"{NOV}/readings", headers=h).json()[0]
    res = pg_client.put(
        f"{NOV}/readings/{row['meter_id']}", headers=h, json={"reading": row["reading"] + 1, "read_on": "2026-12-03"}
    )
    assert res.status_code == 409  # BR-03


def test_dieu_chinh_hoa_don_da_gui_va_no_con_lai(pg_client, session_factory):
    h, hid, _, tenancies = setup(pg_client, session_factory)
    enter_readings(pg_client, h)
    p3 = by_room(pg_client.post(f"{NOV}/invoices/generate", headers=h).json())["P3"]
    url = f"{B}/invoices/{p3['id']}/adjustments"
    assert pg_client.post(url, headers=h, json={"label": "Giảm", "amount": -50000, "note": "x"}).status_code == 409
    pg_client.post(f"{B}/invoices/{p3['id']}/send", headers=h)
    assert pg_client.post(url, headers=h, json={"label": "Giảm", "amount": -50000, "note": " "}).status_code == 422
    adj = pg_client.post(
        url, headers=h, json={"label": "Giảm do mất nước", "amount": -50000, "note": "Mất nước 2 ngày"}
    )
    assert adj.status_code == 201, adj.text
    assert (adj.json()["kind"], adj.json()["total"], adj.json()["adjusts_invoice_id"]) == (
        "adjustment",
        -50000,
        p3["id"],
    )
    pg_client.post(f"{B}/invoices/{adj.json()['id']}/send", headers=h)
    original = pg_client.get(f"{B}/invoices/{p3['id']}", headers=h).json()
    assert original["total"] == 3_692_000  # hóa đơn gốc không bị sửa

    from app.repositories.billing_repository import BillingRepository
    from app.services.billing_service import BillingService

    with session_factory() as db:
        assert BillingService(BillingRepository(db)).get_outstanding_by_tenancy(hid, tenancies["P3"]["id"]) == 3_642_000


def test_thu_cuoi_ky_vao_giua_ky_tinh_theo_ngay(pg_client, session_factory):
    h, _, rooms, tenancies = setup(pg_client, session_factory, collect_mode="postpaid")
    # P3 đổi người: người mới vào ngày 20/11, kỳ 03/11 → 02/12 có 30 ngày, ở 13 ngày
    with session_factory() as db:
        from app.models import Tenancy

        db.get(Tenancy, tenancies["P3"]["id"]).start_date = __import__("datetime").date(2026, 11, 20)
        db.commit()
    enter_readings(pg_client, h)
    p3 = by_room(pg_client.post(f"{NOV}/invoices/generate", headers=h).json())["P3"]
    rent = next(ln for ln in p3["lines"] if ln["label"] == "Tiền phòng")
    assert (rent["days"], rent["period_days"], rent["amount"]) == (13, 30, 1_213_333)


def test_vao_o_dong_mot_thang_lan_thu_dau_thu_phan_con_lai(pg_client, session_factory):
    """Như sổ của nhà anh Tuấn (chị Linh): chốt ngày 1, vào ở 9/3, đóng ngay một tháng (9/3 → 9/4);
    ngày 1/4 thu tiền phòng 21 ngày còn lại của tháng 4 (10/4 → 30/4), còn rác, wifi, xe thu cho tháng 3 đã ở."""
    h, _, rooms, _ = setup(pg_client, session_factory)
    pg_client.patch(H, headers=h, json={"closing_day": 1})
    new = pg_client.post(
        T,
        headers=h,
        json={"room_id": rooms["P8"]["id"], "display_name": "x", "start_date": "2026-03-09"},
    )
    assert new.status_code == 400  # P8 là phòng người nhà
    from app.models import Tenancy

    with session_factory() as db:
        t = db.query(Tenancy).filter(Tenancy.room_id == rooms["P1"]["id"]).one()
        t.start_date, t.end_date = __import__("datetime").date(2026, 1, 1), __import__("datetime").date(2026, 3, 1)
        db.commit()
    tid = pg_client.post(
        T, headers=h, json={"room_id": rooms["P1"]["id"], "display_name": "Linh", "start_date": "2026-03-09"}
    ).json()["id"]
    res = pg_client.post(f"{B}/tenancies/{tid}/move-in-invoice", headers=h)
    assert res.status_code == 200, res.text
    lines = res.json()["lines"]
    assert [(ln["label"], ln["amount"]) for ln in lines] == [("Tiền phòng", 2_000_000)]  # đúng một tháng
    again = pg_client.post(f"{B}/tenancies/{tid}/move-in-invoice", headers=h)
    assert again.json()["id"] == res.json()["id"]

    mar = by_room(pg_client.post(f"{B}/periods/2026/3/invoices/generate", headers=h).json())["P1"]
    a = {ln["label"]: ln for ln in mar["lines"]}
    assert (a["Tiền phòng"]["days"], a["Tiền phòng"]["period_days"]) == (21, 30)
    assert a["Tiền phòng"]["amount"] == 1_400_000  # 2.000.000 × 21 ÷ 30
    assert a["Wifi"]["days"] == 23 and a["Wifi"]["period_days"] == 31  # wifi thu sau: 9/3 → 31/3


def test_chenh_lech_dien(pg_client, session_factory):
    h, _, _, _ = setup(pg_client, session_factory)
    enter_readings(pg_client, h)
    pg_client.put(f"{NOV}/utility-bills", headers=h, json={"total_amount": 1_000_000, "total_kwh": 300})
    pg_client.post(f"{NOV}/invoices/generate", headers=h)
    v = pg_client.get(f"{NOV}/utility-variance", headers=h).json()
    # 7 phòng × 10 số × 3.500 + P3 92 × 3.500 = 245.000 + 322.000 = 567.000
    assert v == {"bill_total": 1_000_000, "collected_from_rooms": 567_000, "variance": 433_000}


def test_ho_khac_va_nguoi_chi_xem(pg_client, session_factory, new_owner):
    h, hid, _, _ = setup(pg_client, session_factory)
    enter_readings(pg_client, h)
    p3 = by_room(pg_client.post(f"{NOV}/invoices/generate", headers=h).json())["P3"]
    other, _ = new_owner("Khác")
    assert pg_client.get(f"{B}/invoices/{p3['id']}", headers=other).status_code == 404
    assert pg_client.post(f"{B}/invoices/{p3['id']}/send", headers=other).status_code == 404
    created = pg_client.post(
        "/api/v1/auth/members", headers=h, json={"username": "em.hd", "display_name": "Em", "can_edit": False}
    ).json()
    tokens = pg_client.post(
        "/api/v1/auth/login", json={"login": "em.hd", "password": created["temporary_password"]}
    ).json()
    changed = pg_client.post(
        "/api/v1/auth/change-password",
        headers=bearer(tokens["access_token"], hid),
        json={"current_password": created["temporary_password"], "new_password": "mat-khau-moi-1"},
    ).json()
    viewer = bearer(changed["access_token"], hid)
    assert pg_client.get(f"{NOV}/invoices", headers=viewer).status_code == 200
    assert pg_client.post(f"{NOV}/invoices/generate", headers=viewer).status_code == 403
    assert pg_client.post(f"{B}/invoices/{p3['id']}/send", headers=viewer).status_code == 403


def test_lam_tron_tung_dong_1000d(pg_client, session_factory):
    h, _, _, _ = setup(pg_client, session_factory, rounding="line_thousand")
    enter_readings(pg_client, h)
    invoices = pg_client.post(f"{NOV}/invoices/generate", headers=h).json()["invoices"]
    assert invoices and all(ln["amount"] % 1000 == 0 for inv in invoices for ln in inv["lines"])
    assert all(inv["rounding_adjustment"] == 0 for inv in invoices)
