"""Lập, xem, gửi, điều chỉnh hóa đơn tháng trên nhà mẫu (FR-ROOM-04, BR-03, BR-04, BR-08, BR-11, BR-15, BR-21).

Nhà mẫu, hạn đóng 3 ngày sau khi gửi, chốt số ngày 3. Hóa đơn tháng 11/2026 gồm tiền phòng tháng 11,
phí cố định tháng 10 và điện nước chốt ngày 03/11.
"""

import time
from datetime import date, timedelta

from app.core.clock import today_vn
from app.models import InvoiceLine, Tenancy
from scripts.seed_nha_mau import seed_nha_mau
from tests.integration.conftest import bearer
from tests.integration.test_seed_va_xem_truoc import login, rooms_of

H = "/api/v1/households/current"
B = "/api/v1/billing"
T = "/api/v1/tenancies"
NOV = f"{B}/periods/2026/11"


def setup(c, session_factory, **settings):
    with session_factory() as db:
        hid = seed_nha_mau(db)
    h = login(c, "0900000001")
    assert c.patch(H, headers=h, json={"closing_day": 3, **settings}).status_code == 200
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


def enter_readings(c, h, period_url=NOV, skip=(), read_on="2026-11-03"):
    for row in c.get(f"{period_url}/readings", headers=h).json():
        if row["meter_name"] in skip:
            continue
        usage = {"Điện P3": 92, "Nước P3": 5}.get(row["meter_name"], 10)
        res = c.put(
            f"{period_url}/readings/{row['meter_id']}",
            headers=h,
            json={"reading": row["previous_reading"] + usage, "read_on": read_on},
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
    assert p3["due_date"] is None  # hạn đóng tính từ ngày gửi
    sent = pg_client.post(f"{B}/invoices/{p3['id']}/send", headers=h).json()
    assert sent["due_date"] == (today_vn() + timedelta(days=3)).isoformat()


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
        f"{NOV}/readings/{row['meter_id']}", headers=h, json={"reading": row["reading"] + 1, "read_on": "2026-11-03"}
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


def test_vao_giua_thang_chua_co_hoa_don_vao_o_thi_tinh_theo_ngay(pg_client, session_factory):
    h, _, _, tenancies = setup(pg_client, session_factory)
    with session_factory() as db:
        db.get(Tenancy, tenancies["P3"]["id"]).start_date = date(2026, 11, 20)
        db.commit()
    enter_readings(pg_client, h)
    p3 = by_room(pg_client.post(f"{NOV}/invoices/generate", headers=h).json())["P3"]
    rent = next(ln for ln in p3["lines"] if ln["label"] == "Tiền phòng")
    assert (rent["days"], rent["period_days"], rent["amount"]) == (11, 30, 1_026_667)  # 20/11 → 30/11
    assert "Wifi" not in [ln["label"] for ln in p3["lines"]]  # tháng 10 chưa ở


def test_vao_o_dong_tien_phong_toi_het_thang_phi_thu_thang_sau(pg_client, session_factory):
    """BA 1.1: vào ở 9/3 đóng tiền phòng 9/3 → 31/3; tháng 4 đóng tiền phòng tháng 4 và phí cố định tháng 3."""
    h, _, rooms, _ = setup(pg_client, session_factory)
    with session_factory() as db:
        t = db.query(Tenancy).filter(Tenancy.room_id == rooms["P1"]["id"]).one()
        t.start_date, t.end_date = date(2026, 1, 1), date(2026, 3, 1)
        db.commit()
    tid = pg_client.post(
        T, headers=h, json={"room_id": rooms["P1"]["id"], "display_name": "Linh", "start_date": "2026-03-09"}
    ).json()["id"]
    res = pg_client.post(f"{B}/tenancies/{tid}/move-in-invoice", headers=h)
    assert res.status_code == 200, res.text
    lines = res.json()["lines"]
    assert [(ln["label"], ln["amount"]) for ln in lines] == [("Tiền phòng", 1_483_871)]  # 2.000.000 × 23 ÷ 31
    assert res.json()["due_date"] == "2026-03-09"
    again = pg_client.post(f"{B}/tenancies/{tid}/move-in-invoice", headers=h)
    assert again.json()["id"] == res.json()["id"]

    mar = by_room(pg_client.post(f"{B}/periods/2026/3/invoices/generate", headers=h).json())["P1"]
    assert not [ln for ln in mar["lines"] if ln["label"] in ("Tiền phòng", "Wifi")]
    apr = by_room(pg_client.post(f"{B}/periods/2026/4/invoices/generate", headers=h).json())["P1"]
    a = {ln["label"]: ln for ln in apr["lines"]}
    assert a["Tiền phòng"]["amount"] == 2_000_000
    assert (a["Wifi"]["days"], a["Wifi"]["period_days"]) == (23, 31)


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
    h, _, _, _ = setup(pg_client, session_factory, rounding="line")
    enter_readings(pg_client, h)
    invoices = pg_client.post(f"{NOV}/invoices/generate", headers=h).json()["invoices"]
    assert invoices and all(ln["amount"] % 1000 == 0 for inv in invoices for ln in inv["lines"])
    assert all(inv["rounding_adjustment"] == 0 for inv in invoices)


def test_tien_phong_da_tren_hoa_don_thang_thi_khong_lap_hoa_don_vao_o(pg_client, session_factory):
    h, _, _, tenancies = setup(pg_client, session_factory)
    with session_factory() as db:
        db.get(Tenancy, tenancies["P3"]["id"]).start_date = date(2026, 11, 20)
        db.commit()
    pg_client.post(f"{NOV}/invoices/generate", headers=h)
    res = pg_client.post(f"{B}/tenancies/{tenancies['P3']['id']}/move-in-invoice", headers=h)
    assert res.status_code == 409 and "hóa đơn tháng" in res.json()["detail"]


def test_phi_co_dinh_da_gui_thi_khong_thu_lai(pg_client, session_factory):
    """Dữ liệu cách cũ: hóa đơn tháng 11 đã gồm wifi của tháng 11, hóa đơn tháng 12 không thu lại."""
    h, _, _, _ = setup(pg_client, session_factory)
    enter_readings(pg_client, h)
    p3 = by_room(pg_client.post(f"{NOV}/invoices/generate", headers=h).json())["P3"]
    pg_client.post(f"{B}/invoices/{p3['id']}/send", headers=h)
    with session_factory() as db:
        wifi = db.query(InvoiceLine).filter_by(invoice_id=p3["id"], label="Wifi").one()
        wifi.meta = {**wifi.meta, "from": "2026-11-01", "to": "2026-12-01"}
        db.commit()
    dec = by_room(pg_client.post(f"{B}/periods/2026/12/invoices/generate", headers=h).json())["P3"]
    labels = [ln["label"] for ln in dec["lines"]]
    assert "Wifi" not in labels and "Tiền phòng" in labels
