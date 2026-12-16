"""Tất toán khi trả phòng (FR-ROOM-09, BR-06, BR-20, BR-22): chỉ số ngày trả, hóa đơn cuối kỳ, khấu trừ, tiền hoàn.

Nhà mẫu cài như nhà anh Tuấn (chốt ngày 3, thu trước). P3 vào ở 01/06/2026, cọc 2.800.000đ, báo 15/11, trả 15/12.
"""

from sqlalchemy import select

from app.models import AuditLog, Invoice, Tenancy
from tests.integration.test_hoa_don_thang import NOV, B, H, T, enter_readings, setup

DEC = f"{B}/periods/2026/12"
DEPOSIT = 2_800_000


def prepare(c, session_factory, notice_date="2026-11-15"):
    h, hid, rooms, tenancies = setup(c, session_factory)
    c.patch(H, headers=h, json={"refund_notice_days": 30, "refund_min_stay_months": 6})
    tid = tenancies["P3"]["id"]
    with session_factory() as db:
        db.get(Tenancy, tid).deposit = DEPOSIT
        db.commit()
    enter_readings(c, h)
    c.post(f"{NOV}/invoices/generate", headers=h)
    c.post(f"{NOV}/invoices/send", headers=h)  # đã thu trước tiền phòng kỳ 12
    assert c.post(f"{T}/{tid}/move-out-notice", headers=h, json={"notice_date": notice_date}).status_code == 200
    return h, hid, tid


def readings(c, h, tid, elec=132, water=7):
    rows = c.get(f"{B}/tenancies/{tid}/final-meters", headers=h, params={"end_date": "2026-12-15"})
    assert rows.status_code == 200, rows.text
    m = {r["meter_name"]: r for r in rows.json()}
    assert (m["Điện P3"]["previous_reading"], m["Nước P3"]["previous_reading"]) == (92, 5)
    return [
        {"meter_id": m["Điện P3"]["meter_id"], "reading": elec},
        {"meter_id": m["Nước P3"]["meter_id"], "reading": water},
    ]


def move_out(c, h, tid, **extra):
    return c.post(f"{T}/{tid}/move-out", headers=h, json={"end_date": "2026-12-15", **extra})


def test_hoan_coc_bang_coc_tru_hoa_don_cuoi_ky_tru_hu_hong(pg_client, session_factory):
    h, hid, tid = prepare(pg_client, session_factory)
    res = move_out(
        pg_client, h, tid, readings=readings(pg_client, h, tid), damage_deduction=300_000, damage_note="Vỡ kính cửa sổ"
    )
    assert res.status_code == 200, res.text
    body = res.json()
    inv = pg_client.get(f"{B}/invoices/{body['final_invoice_id']}", headers=h).json()
    assert inv["kind"] == "final" and inv["status"] == "sent" and inv["total"] == body["final_invoice_total"]
    assert inv["total"] < 0  # thu trước cả kỳ 12, mới ở 12 ngày: phần chưa ở trả lại
    assert body["refund_amount"] == DEPOSIT - inv["total"] - 300_000 and body["still_owed"] == 0
    t = body["tenancy"]
    assert (t["refund_decision"], t["refund_amount"], t["damage_deduction"], t["damage_note"]) == (
        "refund",
        body["refund_amount"],
        300_000,
        "Vỡ kính cửa sổ",
    )
    with session_factory() as db:
        log = db.scalars(select(AuditLog).where(AuditLog.household_id == hid, AuditLog.action == "move_out")).one()
        assert log.after_value["final_invoice_id"] == inv["id"] and log.after_value["damage_deduction"] == 300_000


def test_khau_tru_lon_hon_coc_thi_nguoi_thue_con_no(pg_client, session_factory):
    h, _, tid = prepare(pg_client, session_factory)
    res = move_out(
        pg_client, h, tid, readings=readings(pg_client, h, tid), damage_deduction=9_000_000, damage_note="Hỏng máy lạnh"
    ).json()
    assert res["refund_amount"] == 0
    assert res["still_owed"] == 9_000_000 + res["final_invoice_total"] - DEPOSIT


def test_khong_hoan_coc_nha_giu_coc_van_tra_lai_phan_thu_truoc(pg_client, session_factory):
    h, _, tid = prepare(pg_client, session_factory, notice_date="2026-12-05")  # báo trước 10 ngày
    assert (
        move_out(
            pg_client, h, tid, readings=readings(pg_client, h, tid), damage_deduction=100_000, damage_note="x"
        ).status_code
        == 422
    )  # không hoàn cọc thì không khấu trừ vào cọc
    res = move_out(pg_client, h, tid, readings=readings(pg_client, h, tid))
    assert res.status_code == 200, res.text
    body = res.json()
    assert body["tenancy"]["refund_decision"] == "no_refund"
    assert body["refund_amount"] == -body["final_invoice_total"] and body["still_owed"] == 0


def test_khau_tru_phai_co_ly_do(pg_client, session_factory):
    h, _, tid = prepare(pg_client, session_factory)
    res = move_out(pg_client, h, tid, readings=readings(pg_client, h, tid), damage_deduction=100_000)
    assert res.status_code == 422
    assert move_out(pg_client, h, tid, readings=readings(pg_client, h, tid), damage_deduction=-1).status_code == 422


def test_thieu_chi_so_thi_khong_chot_va_khong_doi_gi(pg_client, session_factory):
    h, hid, tid = prepare(pg_client, session_factory)
    elec_only = readings(pg_client, h, tid)[:1]
    res = move_out(pg_client, h, tid, readings=elec_only)
    assert res.status_code == 409 and "Nước P3" in res.json()["detail"]
    with session_factory() as db:
        assert db.get(Tenancy, tid).end_date is None
        assert db.scalars(select(Invoice).where(Invoice.tenancy_id == tid, Invoice.kind == "final")).all() == []
    # chỉ số nhỏ hơn số cũ cũng bị từ chối
    assert move_out(pg_client, h, tid, readings=readings(pg_client, h, tid, elec=50)).status_code == 422
    # sửa lại đủ thì chốt được, bấm lần hai báo 409
    assert move_out(pg_client, h, tid, readings=readings(pg_client, h, tid)).status_code == 200
    assert move_out(pg_client, h, tid, readings=readings(pg_client, h, tid)).status_code == 409


def test_ho_khac_khong_xem_duoc_dong_ho_tra_phong(pg_client, session_factory, new_owner):
    h, _, tid = prepare(pg_client, session_factory)
    other, _ = new_owner("Khác")
    url = f"{B}/tenancies/{tid}/final-meters"
    assert pg_client.get(url, headers=other, params={"end_date": "2026-12-15"}).status_code == 404
    assert pg_client.get(url, params={"end_date": "2026-12-15"}).status_code == 401
    assert pg_client.get(url, headers=h, params={"end_date": "khong-phai-ngay"}).status_code == 422


def test_phi_ve_sinh_cong_vao_hoa_don_cuoi_ky_tru_khi_tra_phong_sach(pg_client, session_factory):
    h, _, tid = prepare(pg_client, session_factory)
    assert pg_client.patch(H, headers=h, json={"move_out_cleaning_fee": -1}).status_code == 422
    assert pg_client.patch(H, headers=h, json={"move_out_cleaning_fee": None}).status_code == 422
    res = pg_client.patch(H, headers=h, json={"move_out_cleaning_fee": 200_000})
    assert res.json()["move_out_cleaning_fee"] == 200_000
    url = f"{B}/tenancies/{tid}/final-invoice"
    draft = pg_client.post(url, headers=h, json={"end_date": "2026-12-15", "readings": readings(pg_client, h, tid)})
    clean = pg_client.post(
        url,
        headers=h,
        json={"end_date": "2026-12-15", "readings": readings(pg_client, h, tid), "cleaning_waived": True},
    )
    labels = {ln["label"]: ln["amount"] for ln in draft.json()["lines"]}
    assert labels["Phí vệ sinh trả phòng"] == 200_000
    assert "Phí vệ sinh trả phòng" not in {ln["label"] for ln in clean.json()["lines"]}
    assert draft.json()["total"] - clean.json()["total"] == 200_000

    body = move_out(pg_client, h, tid, readings=readings(pg_client, h, tid)).json()
    assert body["refund_amount"] == DEPOSIT - body["final_invoice_total"]
    inv = pg_client.get(f"{B}/invoices/{body['final_invoice_id']}", headers=h).json()
    assert any(ln["label"] == "Phí vệ sinh trả phòng" for ln in inv["lines"])
