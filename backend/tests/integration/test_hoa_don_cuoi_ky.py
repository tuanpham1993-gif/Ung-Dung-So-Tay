"""Hóa đơn cuối kỳ khi trả phòng (FR-ROOM-09, BR-15): chỉ số ghi ngày trả phòng, không tính ngày trả.

Nhà mẫu chốt số ngày 3. Hóa đơn tháng thu trước tiền phòng của tháng, thu sau phí cố định tháng trước.
"""

from datetime import date

from app.models import Tenancy
from tests.integration.test_hoa_don_thang import NOV, B, T, by_room, enter_readings, setup

DEC = f"{B}/periods/2026/12"


def meters_of(c, h, period_url, code):
    return {
        r["meter_name"]: r for r in c.get(f"{period_url}/readings", headers=h).json() if r["meter_name"].endswith(code)
    }


def final(c, h, tid, end, readings):
    return c.post(f"{B}/tenancies/{tid}/final-invoice", headers=h, json={"end_date": end, "readings": readings})


def amounts(inv):
    return {ln["label"]: ln["amount"] for ln in inv["lines"]}


def bill_month(c, h, period_url, read_on):
    enter_readings(c, h, period_url, read_on=read_on)
    c.post(f"{period_url}/invoices/generate", headers=h)
    c.post(f"{period_url}/invoices/send", headers=h)


def give(meter, reading):
    return {"meter_id": meter["meter_id"], "reading": reading}


def test_tra_phong_giua_thang_tra_lai_tien_phong_ngay_chua_o(pg_client, session_factory):
    h, _, _, tenancies = setup(pg_client, session_factory)
    bill_month(pg_client, h, NOV, "2026-11-03")
    bill_month(pg_client, h, DEC, "2026-12-10")  # đã thu tiền phòng tháng 12 và điện đến số 184
    m = meters_of(pg_client, h, DEC, "P3")
    elec, water = m["Điện P3"], m["Nước P3"]
    assert (elec["reading"], water["reading"]) == (184, 10)
    tid = tenancies["P3"]["id"]
    res = final(pg_client, h, tid, "2026-12-16", [give(elec, 224), give(water, 12)])
    assert res.status_code == 200, res.text
    inv = res.json()
    assert inv["kind"] == "final" and inv["warnings"] == []
    a = amounts(inv)
    assert a["Điện"] == 40 * 3_500 and a["Nước"] == 2 * 20_000  # tính tiếp từ lần chốt đã thu
    assert a["Tiền phòng (trả lại ngày chưa ở)"] == 1_354_839 - 2_800_000  # ở 1/12 → 15/12: 15 ngày
    assert a["Giữ xe – Xe máy"] == 193_548  # xe thu sau: 400.000 × 15 ÷ 31
    assert not [label for label in a if "tháng 11" in label]  # phí tháng 11 đã nằm trên hóa đơn tháng 12
    assert inv["total"] == sum(a.values()) < 0

    again = final(pg_client, h, tid, "2026-12-16", [give(elec, 230)])  # còn Nháp: lập lại, không sinh trùng
    assert again.json()["id"] == inv["id"]


def test_tra_phong_truoc_khi_lap_hoa_don_thang_van_thu_phi_thang_truoc(pg_client, session_factory):
    h, _, rooms, tenancies = setup(pg_client, session_factory)
    bill_month(pg_client, h, NOV, "2026-11-03")
    m = meters_of(pg_client, h, DEC, "P3")
    elec, water = m["Điện P3"], m["Nước P3"]
    assert (elec["previous_reading"], water["previous_reading"]) == (92, 5)
    tid = tenancies["P3"]["id"]
    res = final(pg_client, h, tid, "2026-12-16", [give(elec, 140), give(water, 7)])
    a = amounts(res.json())
    assert a["Tiền phòng"] == 1_354_839
    assert a["Giữ xe – Xe máy (tháng 11/2026)"] == 400_000

    # người mới vào P3 ngày 16/12: điện tháng 12 chỉ tính từ số 140 (chỉ số trả phòng)
    with session_factory() as db:
        db.get(Tenancy, tid).end_date = date(2026, 12, 16)
        db.commit()
    pg_client.post(T, headers=h, json={"room_id": rooms["P3"]["id"], "display_name": "Mới", "start_date": "2026-12-16"})
    pg_client.put(f"{DEC}/readings/{elec['meter_id']}", headers=h, json={"reading": 158, "read_on": "2026-12-16"})
    p3 = by_room(pg_client.post(f"{DEC}/invoices/generate", headers=h).json())["P3"]
    elec_line = next(ln for ln in p3["lines"] if ln["label"] == "Điện")
    assert (elec_line["quantity"], elec_line["amount"]) == (18, 18 * 3_500)


def test_ho_khong_hoan_tien_phong_thu_truoc(pg_client, session_factory):
    h, _, _, tenancies = setup(pg_client, session_factory, prepaid_refund_mode="no_refund")
    bill_month(pg_client, h, NOV, "2026-11-03")
    bill_month(pg_client, h, DEC, "2026-12-10")
    m = meters_of(pg_client, h, DEC, "P3")
    res = final(pg_client, h, tenancies["P3"]["id"], "2026-12-16", [give(m["Điện P3"], 224), give(m["Nước P3"], 12)])
    assert not [label for label in amounts(res.json()) if label.startswith("Tiền phòng")]


def test_loi_chi_so_va_ngay(pg_client, session_factory, new_owner):
    h, _, _, tenancies = setup(pg_client, session_factory)
    enter_readings(pg_client, h)
    m = meters_of(pg_client, h, DEC, "P3")
    p1 = meters_of(pg_client, h, DEC, "P1")
    tid = tenancies["P3"]["id"]
    assert (
        final(pg_client, h, tid, "2026-12-15", [{"meter_id": m["Điện P3"]["meter_id"], "reading": 50}]).status_code
        == 422
    )
    assert (
        final(pg_client, h, tid, "2026-12-15", [{"meter_id": p1["Điện P1"]["meter_id"], "reading": 500}]).status_code
        == 422
    )
    assert final(pg_client, h, tid, "2099-01-01", []).status_code == 422
    missing = final(pg_client, h, tid, "2026-12-15", []).json()
    assert any("Chưa nhập chỉ số" in w for w in missing["warnings"])  # chưa ghi số thì không gửi được
    ok = final(
        pg_client,
        h,
        tid,
        "2026-12-15",
        [{"meter_id": m["Điện P3"]["meter_id"], "reading": 132}, {"meter_id": m["Nước P3"]["meter_id"], "reading": 7}],
    ).json()
    assert pg_client.post(f"{B}/invoices/{ok['id']}/send", headers=h).status_code == 200
    assert final(pg_client, h, tid, "2026-12-15", []).status_code == 409  # đã gửi thì không lập lại
    other, _ = new_owner("Khác")
    assert final(pg_client, other, tid, "2026-12-15", []).status_code == 404


def test_tra_phong_truoc_lan_chot_da_thu_thi_hoan_tien_va_khong_thu_dien_lai(pg_client, session_factory):
    h, _, _, tenancies = setup(pg_client, session_factory)
    bill_month(pg_client, h, NOV, "2026-11-03")
    bill_month(pg_client, h, DEC, "2026-12-10")
    tid = tenancies["P3"]["id"]
    for end in ("2026-12-01", "2026-12-08"):  # trả ngày đầu tháng, và ghi lùi ngày trước lần chốt 10/12
        rows = pg_client.get(f"{B}/tenancies/{tid}/final-meters", headers=h, params={"end_date": end}).json()
        assert {r["previous_reading"] for r in rows} == {184, 10}  # số đã thu trên hóa đơn tháng 12
    m = {r["meter_name"]: r for r in rows}
    res = final(pg_client, h, tid, "2026-12-01", [give(m["Điện P3"], 184), give(m["Nước P3"], 10)])
    a = amounts(res.json())
    assert a["Điện"] == 0
    assert a["Tiền phòng (trả lại) (tháng 12/2026)"] == -2_800_000  # đã thu trước, không ở ngày nào


def test_da_gui_hoa_don_cuoi_thi_khong_lap_hoa_don_thang_nua(pg_client, session_factory):
    h, _, _, tenancies = setup(pg_client, session_factory)
    tid = tenancies["P3"]["id"]
    m = meters_of(pg_client, h, DEC, "P3")
    res = final(pg_client, h, tid, "2026-12-01", [give(m["Điện P3"], 10), give(m["Nước P3"], 1)])
    assert pg_client.post(f"{B}/invoices/{res.json()['id']}/send", headers=h).status_code == 200
    with session_factory() as db:
        db.get(Tenancy, tid).end_date = date(2026, 12, 1)
        db.commit()
    nov = pg_client.post(f"{NOV}/invoices/generate", headers=h).json()
    assert "P3" not in by_room(nov) and "P3" in [r["room_code"] for r in nov["skipped"]]
