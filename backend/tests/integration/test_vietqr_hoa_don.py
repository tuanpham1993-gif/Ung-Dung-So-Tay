"""Mã chuyển khoản, VietQR và trang xem hóa đơn công khai (F08, FR-ROOM-05, BR-05, BR-30).

Nhà mẫu, kỳ 11/2026, tài khoản nhận tiền cài ở thiết lập hộ.
"""

import re

import pytest

from app.core import rate_limit
from app.models import Invoice
from app.services import vietqr
from tests.integration.conftest import bearer
from tests.integration.test_hoa_don_thang import NOV, B, H, by_room, enter_readings, setup

P = "/api/v1/public/invoices"
BANK = {"bank_code": "VCB", "bank_account_no": "0123456789", "bank_account_name": "NGUYEN VAN A"}


@pytest.fixture
def qr_calls(monkeypatch):
    """Ghi lại các lần dựng chuỗi VietQR để kiểm số tiền, nội dung."""
    calls = []
    real = vietqr.build_payload

    def spy(*args):
        calls.append(args)
        return real(*args)

    monkeypatch.setattr("app.services.payment_info_service.vietqr.build_payload", spy)
    return calls


@pytest.fixture(autouse=True)
def fresh_limiter():
    rate_limit.public_limiter._hits.clear()
    yield
    rate_limit.public_limiter._hits.clear()


def sent_invoices(c, h, bank=True):
    if bank:
        assert c.patch(H, headers=h, json=BANK).status_code == 200
    enter_readings(c, h)
    invoices = by_room(c.post(f"{NOV}/invoices/generate", headers=h).json())
    for inv in invoices.values():
        assert c.post(f"{B}/invoices/{inv['id']}/send", headers=h).status_code == 200
    return invoices


def info(c, h, invoice_id):
    return c.get(f"{B}/invoices/{invoice_id}/payment-info", headers=h)


def test_ma_chuyen_khoan_cap_mot_lan_khi_gui_va_khong_trung(pg_client, session_factory):
    h, *_ = setup(pg_client, session_factory)
    invoices = sent_invoices(pg_client, h)
    codes = {room: info(pg_client, h, inv["id"]).json()["transfer_code"] for room, inv in invoices.items()}
    assert len(set(codes.values())) == len(codes) >= 7  # mỗi hóa đơn một mã riêng
    assert all(re.fullmatch(r"P\dT1126[A-Z2-9]{4}", c) for c in codes.values()), codes
    p3 = invoices["P3"]["id"]
    again = info(pg_client, h, p3).json()["transfer_code"]
    assert again == codes["P3"]  # xem lại không đổi mã
    assert pg_client.post(f"{B}/invoices/{p3}/send", headers=h).status_code == 409  # gửi lại không đổi mã
    assert info(pg_client, h, p3).json()["transfer_code"] == codes["P3"]


def test_qr_dung_so_tien_con_no_va_noi_dung_la_ma_chuyen_khoan(pg_client, session_factory, qr_calls):
    h, *_ = setup(pg_client, session_factory)
    p3 = sent_invoices(pg_client, h)["P3"]
    body = info(pg_client, h, p3["id"]).json()
    assert body["qr_missing"] is None and body["qr_svg"].startswith("<svg")
    assert body["amount_due"] == p3["total"] == 3_692_000
    assert body["bank"] == {"bank_name": "Vietcombank", "account_no": "0123456789", "account_name": "NGUYEN VAN A"}
    assert qr_calls[-1] == ("970436", "0123456789", 3_692_000, body["transfer_code"])

    paid = pg_client.post(
        f"{B}/invoices/{p3['id']}/payments", headers=h, json={"amount": 1_000_000, "idempotency_key": "thu-mot-phan-1"}
    )
    assert paid.status_code == 201
    body = info(pg_client, h, p3["id"]).json()
    assert body["amount_due"] == 2_692_000
    assert qr_calls[-1][2] == 2_692_000  # QR đổi theo số còn nợ

    pg_client.post(f"{B}/invoices/{p3['id']}/payments", headers=h, json={"idempotency_key": "thu-not-2"})
    body = info(pg_client, h, p3["id"]).json()
    assert (body["amount_due"], body["qr_svg"], body["qr_missing"]) == (0, None, "no_amount")
    assert body["bank"] is not None and body["transfer_code"]  # vẫn thấy tài khoản và mã


def test_dieu_chinh_giu_ma_goc_va_qr_theo_tong_moi(pg_client, session_factory, qr_calls):
    h, *_ = setup(pg_client, session_factory)
    p3 = sent_invoices(pg_client, h)["P3"]
    code = info(pg_client, h, p3["id"]).json()["transfer_code"]
    adj = pg_client.post(
        f"{B}/invoices/{p3['id']}/adjustments", headers=h, json={"label": "Phụ thu", "amount": 50_000, "note": "x"}
    )
    assert adj.status_code == 201
    assert pg_client.post(f"{B}/invoices/{adj.json()['id']}/send", headers=h).status_code == 200
    adj_info = info(pg_client, h, adj.json()["id"]).json()
    assert adj_info["amount_due"] == 50_000 and adj_info["transfer_code"] != code  # bản điều chỉnh có mã riêng
    assert info(pg_client, h, p3["id"]).json()["transfer_code"] == code


def test_chua_cai_ngan_hang_hoac_ngan_hang_go_tu_do_thi_khong_co_qr(pg_client, session_factory):
    h, *_ = setup(pg_client, session_factory)
    p3 = sent_invoices(pg_client, h, bank=False)["P3"]
    body = info(pg_client, h, p3["id"]).json()
    assert (body["qr_svg"], body["qr_missing"], body["bank"]) == (None, "no_bank", None)
    assert body["transfer_code"]  # vẫn có nội dung chuyển khoản
    pg_client.patch(H, headers=h, json={"bank_code": "Vietcombank", "bank_account_no": "0123456789"})  # gõ tự do cũ
    assert info(pg_client, h, p3["id"]).json()["qr_missing"] == "no_bank"
    pg_client.patch(H, headers=h, json={"bank_code": "VCB", "bank_account_no": "12 34"})  # số tài khoản sai
    assert info(pg_client, h, p3["id"]).json()["qr_missing"] == "no_bank"


def test_hoa_don_nhap_409_va_nguoi_la_khong_xem_duoc(pg_client, session_factory, new_owner):
    h, *_ = setup(pg_client, session_factory)
    enter_readings(pg_client, h)
    draft = by_room(pg_client.post(f"{NOV}/invoices/generate", headers=h).json())["P3"]
    assert info(pg_client, h, draft["id"]).status_code == 409
    sent_id = pg_client.post(f"{B}/invoices/{draft['id']}/send", headers=h).json()["id"]
    other, _ = new_owner("Nhà khác")
    assert info(pg_client, other, sent_id).status_code == 404  # hộ khác không thấy
    assert pg_client.get(f"{B}/invoices/{sent_id}/payment-info").status_code == 401
    assert info(pg_client, h, 987654).status_code == 404


def make_viewer(c, h, hid, username="xem.qr"):
    created = c.post(
        "/api/v1/auth/members", headers=h, json={"username": username, "display_name": "Xem", "can_edit": False}
    ).json()
    tokens = c.post("/api/v1/auth/login", json={"login": username, "password": created["temporary_password"]}).json()
    changed = c.post(
        "/api/v1/auth/change-password",
        headers=bearer(tokens["access_token"], hid),
        json={"current_password": created["temporary_password"], "new_password": "mat-khau-moi-1"},
    ).json()
    return bearer(changed["access_token"], hid)


def test_hoa_don_gui_tu_truoc_chua_co_ma_xem_khong_ghi_chi_nguoi_co_quyen_sua_moi_cap(pg_client, session_factory):
    h, hid, *_ = setup(pg_client, session_factory)
    p3 = sent_invoices(pg_client, h)["P3"]
    with session_factory() as db:
        db.get(Invoice, p3["id"]).transfer_code = None
        db.commit()
    viewer = make_viewer(pg_client, h, hid)
    body = info(pg_client, viewer, p3["id"]).json()  # người chỉ xem: đọc được, không cấp mã
    assert (body["transfer_code"], body["qr_svg"], body["qr_missing"]) == (None, None, "no_code")
    assert info(pg_client, h, p3["id"]).json()["transfer_code"] is None  # xem không làm đổi dữ liệu
    assert pg_client.post(f"{B}/invoices/{p3['id']}/transfer-code", headers=viewer).status_code == 403
    assert pg_client.post(f"{B}/invoices/{p3['id']}/transfer-code").status_code == 401
    code = pg_client.post(f"{B}/invoices/{p3['id']}/transfer-code", headers=h).json()["transfer_code"]
    assert code and info(pg_client, viewer, p3["id"]).json()["qr_missing"] is None
    again = pg_client.post(f"{B}/invoices/{p3['id']}/transfer-code", headers=h).json()["transfer_code"]
    assert again == code  # bấm lại không đổi mã


def test_hai_yeu_cau_cung_lay_mot_ma_thi_yeu_cau_sau_tu_sinh_ma_khac(pg_client, session_factory, monkeypatch):
    h, *_ = setup(pg_client, session_factory)
    invoices = sent_invoices(pg_client, h)
    a, b = invoices["P3"], invoices["P2"]
    taken = info(pg_client, h, a["id"]).json()["transfer_code"]
    with session_factory() as db:
        db.get(Invoice, b["id"]).transfer_code = None
        db.commit()
    codes = iter([taken, taken, "P2T1126ZZZZ"])  # hai lần đầu trùng mã của hóa đơn kia
    monkeypatch.setattr("app.services.payment_info_service.vietqr.make_transfer_code", lambda *args: next(codes))
    # mô phỏng đua: kiểm trước báo "chưa ai dùng" dù mã đã bị lấy, nên chỉ ràng buộc duy nhất chặn được
    monkeypatch.setattr(
        "app.repositories.billing_repository.BillingRepository.transfer_code_exists", lambda self, code: False
    )
    res = pg_client.post(f"{B}/invoices/{b['id']}/transfer-code", headers=h)
    assert res.status_code == 200 and res.json()["transfer_code"] == "P2T1126ZZZZ"
    assert info(pg_client, h, a["id"]).json()["transfer_code"] == taken  # hóa đơn kia giữ nguyên mã


def test_het_5_lan_thu_van_trung_thi_bao_503_khong_phai_500(pg_client, session_factory, monkeypatch):
    h, *_ = setup(pg_client, session_factory)
    invoices = sent_invoices(pg_client, h)
    taken = info(pg_client, h, invoices["P3"]["id"]).json()["transfer_code"]
    with session_factory() as db:
        db.get(Invoice, invoices["P2"]["id"]).transfer_code = None
        db.commit()
    monkeypatch.setattr("app.services.payment_info_service.vietqr.make_transfer_code", lambda *args: taken)
    monkeypatch.setattr(
        "app.repositories.billing_repository.BillingRepository.transfer_code_exists", lambda self, code: False
    )
    assert pg_client.post(f"{B}/invoices/{invoices['P2']['id']}/transfer-code", headers=h).status_code == 503


def test_trang_cong_khai_xem_khong_can_dang_nhap_va_khong_lo_thong_tin_noi_bo(pg_client, session_factory):
    h, *_ = setup(pg_client, session_factory)
    p3 = sent_invoices(pg_client, h)["P3"]
    path = info(pg_client, h, p3["id"]).json()["public_path"]
    token = path.removeprefix("/hoa-don/")
    assert len(token) >= 40
    res = pg_client.get(f"{P}/{token}")  # không gửi tiêu đề đăng nhập
    assert res.status_code == 200
    body = res.json()
    assert (body["room_code"], body["tenant_name"], body["total"], body["amount_due"]) == (
        "P3",
        "Khách P3",
        3_692_000,
        3_692_000,
    )
    assert body["qr_svg"].startswith("<svg") and body["bank"]["bank_name"] == "Vietcombank"
    assert "<script" not in body["qr_svg"] and "onload" not in body["qr_svg"]  # SVG chỉ có hình
    assert res.headers["cache-control"] == "no-store" and res.headers["referrer-policy"] == "no-referrer"
    assert sum(ln["amount"] for ln in body["lines"]) + body["rounding_adjustment"] == body["total"]
    dien = next(ln for ln in body["lines"] if ln["label"] == "Điện")
    assert set(dien["detail"]) <= {"previous", "reading", "usage", "meter_type"}
    text = res.text
    for secret in ("household_id", "phone", "note", "warnings", "public_token", "tenancy_id", "room_id"):
        assert secret not in text, secret


def test_dia_chi_cong_khai_sai_nhap_hoac_huy_deu_404_giong_nhau(pg_client, session_factory):
    h, hid, *_ = setup(pg_client, session_factory)
    invoices = sent_invoices(pg_client, h)
    p3, p2 = invoices["P3"], invoices["P2"]
    token = info(pg_client, h, p3["id"]).json()["public_path"].removeprefix("/hoa-don/")
    wrong = pg_client.get(f"{P}/{'x' * 43}")
    short = pg_client.get(f"{P}/abc")
    assert wrong.status_code == short.status_code == 404 and wrong.json() == short.json()
    with session_factory() as db:  # hóa đơn bị hủy: đường dẫn hết hiệu lực ngay
        db.get(Invoice, p3["id"]).status = "cancelled"
        db.get(Invoice, p2["id"]).status = "draft"
        db.commit()
    p2_token = token  # P2 chưa có token riêng trong test này: lấy lại từ DB
    with session_factory() as db:
        p2_token = db.get(Invoice, p2["id"]).public_token
    cancelled = pg_client.get(f"{P}/{token}")
    drafted = pg_client.get(f"{P}/{p2_token}")
    assert cancelled.status_code == drafted.status_code == 404
    assert cancelled.json() == wrong.json() == drafted.json()  # không lộ hóa đơn có tồn tại hay không


def test_gioi_han_so_lan_goi_duong_cong_khai(pg_client, monkeypatch):
    monkeypatch.setattr(rate_limit.public_limiter, "limit", 3)
    codes = [pg_client.get(f"{P}/{'a' * 43}").status_code for _ in range(5)]
    assert codes == [404, 404, 404, 429, 429]


def test_danh_sach_ngan_hang_can_dang_nhap_va_khong_lo_ma_so(pg_client, new_owner):
    h, _ = new_owner()
    assert pg_client.get("/api/v1/setup/banks").status_code == 401
    banks = pg_client.get("/api/v1/setup/banks", headers=h).json()
    assert {"code": "VCB", "name": "Vietcombank"} in banks and "bin" not in banks[0]
