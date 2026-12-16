"""Hóa đơn cuối kỳ khi trả phòng (FR-ROOM-09, BR-15): chỉ số ghi ngày trả phòng, tính tiền đến ngày đó.

Nhà anh Tuấn: chốt ngày 3, thu trước. Kỳ 12/2026 = 03/12 → 02/01 (31 ngày). P3 trả phòng ngày 15/12: tính hết
ngày dọn đi, ở 13 ngày (03/12 → 15/12).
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


def test_thu_truoc_tra_phong_giua_ky_tra_lai_ngay_chua_o(pg_client, session_factory):
    h, _, rooms, tenancies = setup(pg_client, session_factory)
    enter_readings(pg_client, h)
    pg_client.post(f"{NOV}/invoices/generate", headers=h)
    pg_client.post(f"{NOV}/invoices/send", headers=h)  # đã thu trước tiền phòng kỳ 12 (P3: 2.800.000đ)
    m = meters_of(pg_client, h, DEC, "P3")
    elec, water = m["Điện P3"], m["Nước P3"]
    assert (elec["previous_reading"], water["previous_reading"]) == (92, 5)
    tid = tenancies["P3"]["id"]
    res = final(
        pg_client,
        h,
        tid,
        "2026-12-15",
        [{"meter_id": elec["meter_id"], "reading": 132}, {"meter_id": water["meter_id"], "reading": 7}],
    )
    assert res.status_code == 200, res.text
    inv = res.json()
    assert inv["kind"] == "final" and inv["warnings"] == []
    a = amounts(inv)
    assert a["Điện"] == 40 * 3_500 and a["Nước"] == 2 * 20_000
    assert a["Tiền phòng (trả lại ngày chưa ở)"] == 1_174_194 - 2_800_000  # 2.800.000 × 13 ÷ 31 − đã thu
    assert a["Giữ xe – Xe máy"] == 167_742  # xe thu sau: tính 13 ngày đã ở (400.000 × 13 ÷ 31)
    assert inv["total"] == sum(a.values()) < 0  # nhà trả lại tiền cho người thuê

    # gọi lại khi còn Nháp: lập lại, không sinh trùng
    again = final(pg_client, h, tid, "2026-12-15", [{"meter_id": elec["meter_id"], "reading": 140}])
    assert again.json()["id"] == inv["id"]

    # người mới vào P3 ngày 16/12: kỳ 12 chỉ trả điện từ số 140 (chỉ số trả phòng), không trả phần người cũ
    with session_factory() as db:
        db.get(Tenancy, tid).end_date = date(2026, 12, 15)
        db.commit()
    pg_client.post(T, headers=h, json={"room_id": rooms["P3"]["id"], "display_name": "Mới", "start_date": "2026-12-16"})
    pg_client.put(f"{DEC}/readings/{elec['meter_id']}", headers=h, json={"reading": 158, "read_on": "2026-12-16"})
    p3 = by_room(pg_client.post(f"{DEC}/invoices/generate", headers=h).json())["P3"]
    elec_line = next(ln for ln in p3["lines"] if ln["label"] == "Điện")
    assert (elec_line["quantity"], elec_line["amount"]) == (18, 18 * 3_500)


def test_thu_cuoi_ky_tra_phong_tinh_den_ngay_tra(pg_client, session_factory):
    h, _, _, tenancies = setup(pg_client, session_factory, collect_mode="postpaid")
    enter_readings(pg_client, h)
    m = meters_of(pg_client, h, DEC, "P3")
    res = final(
        pg_client,
        h,
        tenancies["P3"]["id"],
        "2026-12-15",
        [{"meter_id": m["Điện P3"]["meter_id"], "reading": 132}, {"meter_id": m["Nước P3"]["meter_id"], "reading": 7}],
    )
    a = amounts(res.json())
    assert a["Tiền phòng"] == 1_174_194 and a["Wifi"] == 20_968 and a["Điện"] == 140_000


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
