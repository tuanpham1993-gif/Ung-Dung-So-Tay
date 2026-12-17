"""Người mới vào, gửi trước tiền phòng, hủy nháp (FR-ROOM-04, BR-03, BR-04, BR-15, BR-27).

Theo ví dụ của chủ nhà: chốt số ngày 3, vào ở ngày 1, lần chốt trong tháng vào ở không thu; tháng sau thu
14 số của tháng trước cộng 100 số mới. Ở đây là vào 1/10, chốt 3/10 và 3/11.
"""

from datetime import date

from app.models import Invoice, Tenancy
from tests.integration.conftest import bearer
from tests.integration.test_hoa_don_thang import NOV, B, T, by_room, enter_readings, setup

OCT = f"{B}/periods/2026/10"
DEC = f"{B}/periods/2026/12"
ELEC = "Điện P1"


def newcomer(c, session_factory):
    """P1 đổi người: khách mới vào ngày 1/10, cọc 2.000.000đ, điện lúc nhận phòng 500, nước 50."""
    h, hid, rooms, tenancies = setup(c, session_factory)
    with session_factory() as db:
        db.get(Tenancy, tenancies["P1"]["id"]).end_date = date(2026, 10, 1)
        db.commit()
    body = {"room_id": rooms["P1"]["id"], "display_name": "A", "start_date": "2026-10-01", "deposit": 2_000_000}
    tid = c.post(T, headers=h, json=body).json()["id"]
    meters = {r["meter_name"]: r["meter_id"] for r in c.get(f"{B}/tenancies/{tid}/move-in-meters", headers=h).json()}
    res = move_in_readings(c, h, tid, {meters[ELEC]: 500, meters["Nước P1"]: 50})
    assert res.status_code == 200, res.text
    return h, hid, tid, meters


def move_in_readings(c, h, tid, values):
    body = {"readings": [{"meter_id": k, "reading": v} for k, v in values.items()]}
    return c.put(f"{B}/tenancies/{tid}/move-in-readings", headers=h, json=body)


def read(c, h, url, meter_id, reading, day):
    res = c.put(f"{url}/readings/{meter_id}", headers=h, json={"reading": reading, "read_on": day})
    assert res.status_code == 200, res.text


def generate(c, h, url):
    return by_room(c.post(f"{url}/invoices/generate", headers=h).json())


def amounts(inv):
    return {ln["label"]: ln["amount"] for ln in inv["lines"]}


def test_thang_vao_o_khong_thu_dien_nuoc_thang_sau_thu_du(pg_client, session_factory):
    h, _, tid, m = newcomer(pg_client, session_factory)
    first = pg_client.post(f"{B}/tenancies/{tid}/move-in-invoice", headers=h).json()
    a = amounts(first)
    assert a["Tiền cọc"] == 2_000_000 and first["total"] == 2_000_000 + a["Tiền phòng"]
    pg_client.post(f"{B}/invoices/{first['id']}/send", headers=h)

    read(pg_client, h, OCT, m[ELEC], 514, "2026-10-03")
    read(pg_client, h, OCT, m["Nước P1"], 51, "2026-10-03")
    assert "P1" not in generate(pg_client, h, OCT)  # không đóng gì

    read(pg_client, h, NOV, m[ELEC], 614, "2026-11-03")
    read(pg_client, h, NOV, m["Nước P1"], 56, "2026-11-03")
    p1 = generate(pg_client, h, NOV)["P1"]
    elec = next(ln for ln in p1["lines"] if ln["label"] == "Điện")
    assert (elec["quantity"], elec["amount"]) == (114, 114 * 3_500)
    assert (elec["meta"]["previous"], elec["meta"]["reading"]) == (500, 614)
    water = next(ln for ln in p1["lines"] if ln["label"] == "Nước")
    assert water["quantity"] == 6
    labels = amounts(p1)
    assert "Tiền phòng" in labels and "Wifi" in labels and "Tiền cọc" not in labels
    assert p1["total"] == sum(labels.values())


def test_chi_so_luc_vao_o_sai_hoac_da_thu_thi_tu_choi(pg_client, session_factory, new_owner):
    h, _, tid, m = newcomer(pg_client, session_factory)
    assert move_in_readings(pg_client, h, tid, {999_999: 1}).status_code == 422
    read(pg_client, h, NOV, m[ELEC], 614, "2026-11-03")
    read(pg_client, h, NOV, m["Nước P1"], 56, "2026-11-03")
    p1 = generate(pg_client, h, NOV)["P1"]
    pg_client.post(f"{B}/invoices/{p1['id']}/send", headers=h)
    assert move_in_readings(pg_client, h, tid, {m[ELEC]: 500}).status_code == 409
    other, _ = new_owner("Khác")
    assert move_in_readings(pg_client, other, tid, {m[ELEC]: 500}).status_code == 404


def test_gui_truoc_tien_phong_roi_thang_sau_tinh_gop(pg_client, session_factory):
    h, _, _, _ = setup(pg_client, session_factory)
    enter_readings(pg_client, h, skip=(ELEC,))
    invoices = generate(pg_client, h, NOV)
    p1 = invoices["P1"]
    url = f"{B}/invoices/{p1['id']}"
    assert pg_client.post(f"{B}/invoices/{invoices['P3']['id']}/send-rent-only", headers=h, json={}).status_code == 409
    res = pg_client.post(f"{url}/send-rent-only", headers=h, json={"reason": "Chưa đọc được đồng hồ"})
    assert res.status_code == 200, res.text
    assert res.json()["status"] == "sent" and res.json()["warnings"] == []
    assert not [label for label in amounts(res.json()) if label in ("Điện", "Nước")]
    assert "Tiền phòng" in amounts(res.json())

    rows = pg_client.get(f"{DEC}/readings", headers=h).json()
    meter = next(r for r in rows if r["meter_name"] == ELEC)["meter_id"]
    read(pg_client, h, DEC, meter, 25, "2026-12-03")
    elec = next(ln for ln in generate(pg_client, h, DEC)["P1"]["lines"] if ln["label"] == "Điện")
    assert (elec["meta"]["previous"], elec["quantity"]) == (0, 25)  # gộp cả tháng 11 chưa thu


def test_gui_phong_nay_khong_khoa_chi_so_phong_con_thieu(pg_client, session_factory):
    h, _, _, _ = setup(pg_client, session_factory)
    enter_readings(pg_client, h, skip=(ELEC,))
    invoices = generate(pg_client, h, NOV)
    pg_client.post(f"{B}/invoices/{invoices['P3']['id']}/send", headers=h)
    rows = pg_client.get(f"{NOV}/readings", headers=h).json()
    meter = next(r for r in rows if r["meter_name"] == ELEC)["meter_id"]
    read(pg_client, h, NOV, meter, 10, "2026-11-03")
    assert generate(pg_client, h, NOV)["P1"]["warnings"] == []


def test_huy_nhap_roi_lap_lai_va_khong_huy_hoa_don_da_gui(pg_client, session_factory):
    h, _, _, _ = setup(pg_client, session_factory)
    enter_readings(pg_client, h)
    p3 = generate(pg_client, h, NOV)["P3"]
    url = f"{B}/invoices/{p3['id']}"
    assert pg_client.post(f"{url}/cancel", headers=h).json()["status"] == "cancelled"
    assert pg_client.post(f"{url}/send", headers=h).status_code == 409
    assert pg_client.post(f"{url}/payments", headers=h, json={}).status_code == 409
    listed = pg_client.get(f"{NOV}/invoices", headers=h).json()
    assert p3["id"] not in [i["id"] for i in listed]
    again = generate(pg_client, h, NOV)["P3"]
    assert again["id"] != p3["id"] and again["total"] == p3["total"]
    pg_client.post(f"{B}/invoices/{again['id']}/send", headers=h)
    assert pg_client.post(f"{B}/invoices/{again['id']}/cancel", headers=h).status_code == 409
    with session_factory() as db:
        assert len(db.get(Invoice, again["id"]).public_token) == 43


def test_tra_phong_tu_huy_hoa_don_thang_con_nhap(pg_client, session_factory):
    h, _, _, tenancies = setup(pg_client, session_factory)
    tid = tenancies["P3"]["id"]
    enter_readings(pg_client, h)
    draft = generate(pg_client, h, NOV)["P3"]
    rows = pg_client.get(f"{B}/tenancies/{tid}/final-meters", headers=h, params={"end_date": "2026-12-01"}).json()
    readings = [{"meter_id": r["meter_id"], "reading": r["previous_reading"] + 100} for r in rows]
    res = pg_client.post(
        f"{B}/tenancies/{tid}/final-invoice", headers=h, json={"end_date": "2026-12-01", "readings": readings}
    )
    final = res.json()
    assert pg_client.post(f"{B}/invoices/{final['id']}/send", headers=h).status_code == 200
    assert pg_client.get(f"{B}/invoices/{draft['id']}", headers=h).json()["status"] == "cancelled"
    assert amounts(final)["Tiền phòng"] == 2_800_000  # tiền phòng tháng 11 chưa thu, vào hóa đơn cuối


def meter_of(c, h, url, name=ELEC):
    return next(r["meter_id"] for r in c.get(f"{url}/readings", headers=h).json() if r["meter_name"] == name)


def elec_line(invoice):
    return next(ln for ln in invoice["lines"] if ln["label"] == "Điện")


def send(c, h, invoice):
    return c.post(f"{B}/invoices/{invoice['id']}/send", headers=h)


def test_nhap_thang_truoc_chua_gui_khong_bi_thu_hai_lan(pg_client, session_factory):
    h, _, _, _ = setup(pg_client, session_factory)
    enter_readings(pg_client, h)
    nov = generate(pg_client, h, NOV)["P1"]
    read(pg_client, h, DEC, meter_of(pg_client, h, DEC), 25, "2026-12-03")
    read(pg_client, h, DEC, meter_of(pg_client, h, DEC, "Nước P1"), 20, "2026-12-03")
    dec = generate(pg_client, h, DEC)["P1"]
    assert elec_line(dec)["quantity"] == 25  # gồm cả 10 số của nháp tháng 11 chưa gửi
    assert send(pg_client, h, dec).status_code == 200
    assert send(pg_client, h, nov).status_code == 409
    again = generate(pg_client, h, NOV)["P1"]  # lập lại: chỉ còn tiền phòng và phí
    assert "Điện" not in amounts(again) and "Tiền phòng" in amounts(again)


def test_gui_truoc_roi_thay_dong_ho_van_thu_du(pg_client, session_factory):
    h, _, _, _ = setup(pg_client, session_factory)
    enter_readings(pg_client, h, skip=(ELEC,))
    p1 = generate(pg_client, h, NOV)["P1"]
    assert pg_client.post(f"{B}/invoices/{p1['id']}/send-rent-only", headers=h, json={}).status_code == 200
    meter = meter_of(pg_client, h, NOV)
    read(pg_client, h, NOV, meter, 12, "2026-11-03")  # nhập bù sau khi gửi trước
    res = pg_client.put(
        f"{DEC}/readings/{meter}",
        headers=h,
        json={
            "reading": 7,
            "read_on": "2026-12-03",
            "replacement_reason": "Hỏng",
            "old_meter_end": 20,
            "new_meter_start": 0,
        },
    )
    assert res.status_code == 200, res.text
    assert elec_line(generate(pg_client, h, DEC)["P1"])["quantity"] == 27  # 0 → 20 đồng hồ cũ, 0 → 7 đồng hồ mới


def test_chi_so_luc_vao_go_nham_thi_canh_bao(pg_client, session_factory):
    h, _, tid, m = newcomer(pg_client, session_factory)
    assert move_in_readings(pg_client, h, tid, {m[ELEC]: 5000}).status_code == 200
    read(pg_client, h, NOV, m[ELEC], 614, "2026-11-03")
    read(pg_client, h, NOV, m["Nước P1"], 56, "2026-11-03")
    p1 = generate(pg_client, h, NOV)["P1"]
    assert any("thấp hơn số đã tính" in w for w in p1["warnings"])
    assert send(pg_client, h, p1).status_code == 409


def test_chua_gui_hoa_don_vao_o_co_coc_thi_khong_chot_tra_phong(pg_client, session_factory):
    h, _, tid, m = newcomer(pg_client, session_factory)
    pg_client.post(f"{B}/tenancies/{tid}/move-in-invoice", headers=h)
    res = pg_client.post(
        f"{B}/tenancies/{tid}/final-invoice",
        headers=h,
        json={
            "end_date": "2026-11-01",
            "readings": [{"meter_id": m[ELEC], "reading": 600}, {"meter_id": m["Nước P1"], "reading": 60}],
        },
    )
    assert send(pg_client, h, res.json()).status_code == 409


def test_hoa_don_da_huy_khong_dieu_chinh_duoc_va_phan_quyen(pg_client, session_factory, new_owner):
    h, hid, tid, m = newcomer(pg_client, session_factory)
    enter_readings(pg_client, h)
    p3 = generate(pg_client, h, NOV)["P3"]
    url = f"{B}/invoices/{p3['id']}"
    other, _ = new_owner("Khác")
    for path in ("cancel", "send-rent-only"):
        assert pg_client.post(f"{url}/{path}", headers=other, json={}).status_code == 404
        assert pg_client.post(f"{url}/{path}", json={}).status_code == 401
    assert pg_client.get(f"{B}/tenancies/{tid}/move-in-meters", headers=other).status_code == 404

    created = pg_client.post(
        "/api/v1/auth/members", headers=h, json={"username": "em.hd2", "display_name": "Em", "can_edit": False}
    ).json()
    tokens = pg_client.post(
        "/api/v1/auth/login", json={"login": "em.hd2", "password": created["temporary_password"]}
    ).json()
    changed = pg_client.post(
        "/api/v1/auth/change-password",
        headers=bearer(tokens["access_token"], hid),
        json={"current_password": created["temporary_password"], "new_password": "mat-khau-moi-1"},
    ).json()
    viewer = bearer(changed["access_token"], hid)
    assert pg_client.post(f"{url}/cancel", headers=viewer).status_code == 403
    assert pg_client.post(f"{url}/send-rent-only", headers=viewer, json={}).status_code == 403
    assert move_in_readings(pg_client, viewer, tid, {m[ELEC]: 500}).status_code == 403

    assert pg_client.post(f"{url}/cancel", headers=h).status_code == 200
    res = pg_client.post(f"{url}/adjustments", headers=h, json={"label": "x", "amount": 1000, "note": "x"})
    assert res.status_code == 409
