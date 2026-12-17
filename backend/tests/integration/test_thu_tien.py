"""Nút Đã thu, hủy lần thu, bảng thu của kỳ trên nhà mẫu (F08 FR-ROOM-06, F07 FR-ROOM-01, NFR-07)."""

from datetime import date

from app.models import AuditLog, Invoice
from tests.integration.conftest import bearer
from tests.integration.test_hoa_don_thang import NOV, B, by_room, enter_readings, setup


def sent_p3(c, session_factory):
    h, hid, rooms, tenancies = setup(c, session_factory)
    enter_readings(c, h)
    invoices = by_room(c.post(f"{NOV}/invoices/generate", headers=h).json())
    p3 = c.post(f"{B}/invoices/{invoices['P3']['id']}/send", headers=h).json()
    return h, hid, p3, invoices


def pay(c, h, invoice_id, **body):
    return c.post(f"{B}/invoices/{invoice_id}/payments", headers=h, json=body)


def test_thu_du_mot_lan(pg_client, session_factory):
    h, hid, p3, _ = sent_p3(pg_client, session_factory)
    res = pay(pg_client, h, p3["id"])
    assert res.status_code == 201, res.text
    body = res.json()
    assert body["payment"]["amount"] == 3_692_000 and body["payment"]["method"] == "cash"
    assert body["invoice"]["status"] == "paid" and body["invoice"]["paid_amount"] == 3_692_000
    assert pay(pg_client, h, p3["id"], amount=1000).status_code == 409  # đã thu đủ
    with session_factory() as db:
        log = db.query(AuditLog).filter_by(household_id=hid, action="record_payment").one()
        assert log.after_value["amount"] == 3_692_000


def test_thu_thieu_roi_thu_tiep_va_chan_thu_qua(pg_client, session_factory):
    h, _, p3, _ = sent_p3(pg_client, session_factory)
    first = pay(pg_client, h, p3["id"], amount=3_000_000, method="transfer", note="  đóng   trước ")
    assert first.json()["invoice"]["status"] == "partially_paid"
    assert first.json()["payment"]["note"] == "đóng trước"
    over = pay(pg_client, h, p3["id"], amount=700_000)
    assert over.status_code == 422 and "692.000đ" in over.json()["detail"]
    rest = pay(pg_client, h, p3["id"])
    assert rest.json()["payment"]["amount"] == 692_000 and rest.json()["invoice"]["status"] == "paid"
    history = pg_client.get(f"{B}/invoices/{p3['id']}/payments", headers=h).json()
    assert [p["amount"] for p in history] == [3_000_000, 692_000]


def test_bam_hai_lan_cung_ma_khong_ghi_trung(pg_client, session_factory):
    h, _, p3, invoices = sent_p3(pg_client, session_factory)
    a = pay(pg_client, h, p3["id"], amount=1_000_000, idempotency_key="bam-mot-lan-123")
    b = pay(pg_client, h, p3["id"], amount=1_000_000, idempotency_key="bam-mot-lan-123")
    assert a.json()["payment"]["id"] == b.json()["payment"]["id"]
    assert b.json()["invoice"]["paid_amount"] == 1_000_000
    other = pay(pg_client, h, invoices["P1"]["id"], idempotency_key="bam-mot-lan-123")
    assert other.status_code in (404, 409)  # P1 còn nháp hoặc mã đã dùng


def test_chua_gui_ngay_tuong_lai_va_so_sai(pg_client, session_factory):
    h, _, p3, invoices = sent_p3(pg_client, session_factory)
    draft = pay(pg_client, h, invoices["P1"]["id"])
    assert draft.status_code == 409 and "Nháp" in draft.json()["detail"]
    assert pay(pg_client, h, p3["id"], paid_on="2099-01-01").status_code == 422
    assert pay(pg_client, h, p3["id"], amount=-5).status_code == 422
    assert pay(pg_client, h, p3["id"], method="bitcoin").status_code == 422
    assert pay(pg_client, h, 999_999).status_code == 404


def test_huy_lan_thu_phai_co_ly_do_va_tinh_lai(pg_client, session_factory):
    h, hid, p3, _ = sent_p3(pg_client, session_factory)
    payment = pay(pg_client, h, p3["id"]).json()["payment"]
    url = f"{B}/payments/{payment['id']}/void"
    assert pg_client.post(url, headers=h, json={"reason": "  "}).status_code == 422
    res = pg_client.post(url, headers=h, json={"reason": "Bấm nhầm phòng"})
    assert res.status_code == 200, res.text
    assert res.json()["invoice"]["status"] == "sent" and res.json()["invoice"]["paid_amount"] == 0
    assert res.json()["payment"]["voided"] is True
    assert pg_client.post(url, headers=h, json={"reason": "lần 2"}).status_code == 409
    history = pg_client.get(f"{B}/invoices/{p3['id']}/payments", headers=h).json()
    assert len(history) == 1 and history[0]["void_reason"] == "Bấm nhầm phòng"  # không xóa
    assert pay(pg_client, h, p3["id"]).json()["invoice"]["status"] == "paid"  # thu lại được
    with session_factory() as db:
        assert db.query(AuditLog).filter_by(household_id=hid, action="void_payment").count() == 1


def test_bang_thu_cua_ky(pg_client, session_factory):
    h, _, p3, _ = sent_p3(pg_client, session_factory)
    pay(pg_client, h, p3["id"], amount=692_000)
    with session_factory() as db:  # cho hóa đơn đã quá hạn
        db.get(Invoice, p3["id"]).due_date = date(2026, 11, 10)
        db.commit()
    res = pg_client.get(f"{NOV}/collection", headers=h)
    assert res.status_code == 200, res.text
    body = res.json()
    assert (body["billed"], body["paid"], body["owed"]) == (3_692_000, 692_000, 3_000_000)
    rooms = {r["room_code"]: r for g in body["groups"] for r in g["rooms"]}
    p3_row = rooms["P3"]["tenants"][0]
    assert p3_row["tenant_name"] == "Khách P3" and p3_row["owed"] == 3_000_000
    assert p3_row["status"] == "overdue"  # hạn 10/11 đã qua
    assert rooms["P1"]["tenants"][0]["status"] == "draft"
    assert rooms["P8"]["room_type"] == "family" and rooms["P8"]["tenants"] == []
    names = [g["name"] for g in body["groups"]]
    assert len(names) == len(set(names)) and all(n for n in names)


def test_bang_thu_hoan_tien_khi_dieu_chinh_giam(pg_client, session_factory):
    h, _, p3, _ = sent_p3(pg_client, session_factory)
    pay(pg_client, h, p3["id"])
    adj = pg_client.post(
        f"{B}/invoices/{p3['id']}/adjustments",
        headers=h,
        json={"label": "Giảm", "amount": -50_000, "note": "Mất nước 2 ngày"},
    ).json()
    pg_client.post(f"{B}/invoices/{adj['id']}/send", headers=h)
    assert pay(pg_client, h, adj["id"], amount=50_000).status_code == 422  # phải là trả lại
    back = pay(pg_client, h, adj["id"])
    assert back.status_code == 201 and back.json()["payment"]["amount"] == -50_000
    assert back.json()["invoice"]["status"] == "paid"


def test_quyen_nguoi_nha_chi_xem_va_ho_khac(pg_client, session_factory, new_owner):
    h, hid, p3, _ = sent_p3(pg_client, session_factory)
    created = pg_client.post(
        "/api/v1/auth/members", headers=h, json={"username": "me.chi.xem", "display_name": "Mẹ", "can_edit": False}
    ).json()
    tokens = pg_client.post(
        "/api/v1/auth/login", json={"login": "me.chi.xem", "password": created["temporary_password"]}
    ).json()
    changed = pg_client.post(
        "/api/v1/auth/change-password",
        headers=bearer(tokens["access_token"], hid),
        json={"current_password": created["temporary_password"], "new_password": "mat-khau-moi-1"},
    ).json()
    family = bearer(changed["access_token"], hid)
    assert pg_client.get(f"{NOV}/collection", headers=family).status_code == 200
    assert pg_client.get(f"{B}/invoices/{p3['id']}/payments", headers=family).status_code == 200
    assert pay(pg_client, family, p3["id"]).status_code == 403
    assert pay(pg_client, {}, p3["id"]).status_code == 401

    other, _ = new_owner("Nhà khác")
    assert pay(pg_client, other, p3["id"]).status_code == 404
    assert pg_client.get(f"{B}/invoices/{p3['id']}/payments", headers=other).status_code == 404
    payment = pay(pg_client, h, p3["id"]).json()["payment"]
    assert pg_client.post(f"{B}/payments/{payment['id']}/void", headers=other, json={"reason": "x"}).status_code == 404
