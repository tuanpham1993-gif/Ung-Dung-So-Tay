"""Đổi ngày chốt (BR-27): chưa gửi hóa đơn thì đổi ngay; đã gửi thì ghi đề nghị, chủ nhà xác nhận từ kỳ sau.

Nhà mẫu, ngày chốt 3. "Hôm nay" được đặt trong tháng 11/2026 bằng cách thay đồng hồ của router.
"""

from datetime import date

import pytest

from tests.integration.conftest import bearer
from tests.integration.test_hoa_don_thang import NOV, B, H, enter_readings, setup

CLOSING = f"{H}/closing-day"


@pytest.fixture
def today(monkeypatch):
    """Đặt 'hôm nay' của router hộ; trả về hàm đổi ngày."""
    state = {"day": date(2026, 11, 20)}
    monkeypatch.setattr("app.routers.households.today_vn", lambda: state["day"])
    return state


def get(c, h):
    return c.get(H, headers=h).json()


def send_november(c, h):
    enter_readings(c, h)
    assert c.post(f"{NOV}/invoices/generate", headers=h).status_code == 200
    res = c.post(f"{NOV}/invoices/send", headers=h)
    assert res.status_code == 200 and res.json()["sent"]


def test_chua_gui_hoa_don_thi_doi_ngay_chot_ngay(pg_client, session_factory, today):
    h, *_ = setup(pg_client, session_factory)
    res = pg_client.patch(H, headers=h, json={"closing_day": 10})
    assert res.status_code == 200
    body = res.json()
    assert (body["closing_day"], body["pending_closing_day"], body["pending_closing_from"]) == (10, None, None)


def test_da_gui_hoa_don_thi_chi_ghi_de_nghi_ap_dung_tu_ky_sau(pg_client, session_factory, today):
    h, *_ = setup(pg_client, session_factory)
    send_november(pg_client, h)
    body = pg_client.patch(H, headers=h, json={"closing_day": 10}).json()
    assert body["closing_day"] == 3  # chưa đổi
    assert (body["pending_closing_day"], body["pending_closing_from"]) == (10, "2026-12-01")
    # đề nghị khác thay đề nghị cũ; đề nghị trùng ngày đang dùng thì bỏ đề nghị
    body = pg_client.patch(H, headers=h, json={"closing_day": 15}).json()
    assert body["pending_closing_day"] == 15
    body = pg_client.patch(H, headers=h, json={"closing_day": 3}).json()
    assert (body["closing_day"], body["pending_closing_day"]) == (3, None)


def test_ky_sau_cua_thang_12_la_thang_1_nam_sau():
    from app.services.households_service import _first_of_next_month

    assert _first_of_next_month(date(2026, 12, 15)) == date(2027, 1, 1)
    assert _first_of_next_month(date(2026, 11, 30)) == date(2026, 12, 1)


def test_xac_nhan_chi_duoc_tu_ky_sau(pg_client, session_factory, today):
    h, *_ = setup(pg_client, session_factory)
    send_november(pg_client, h)
    pg_client.patch(H, headers=h, json={"closing_day": 10})
    early = pg_client.post(f"{CLOSING}/confirm", headers=h)
    assert early.status_code == 409 and "01/12/2026" in early.json()["detail"]
    today["day"] = date(2026, 12, 2)  # kỳ 12 chưa gửi hóa đơn nào
    done = pg_client.post(f"{CLOSING}/confirm", headers=h)
    assert done.status_code == 200
    assert (done.json()["closing_day"], done.json()["pending_closing_day"]) == (10, None)
    # bấm lần hai: không còn đề nghị, không đổi gì
    again = pg_client.post(f"{CLOSING}/confirm", headers=h)
    assert again.status_code == 409 and get(pg_client, h)["closing_day"] == 10


def test_xac_nhan_bi_chan_neu_ky_moi_da_gui_hoa_don(pg_client, session_factory, today):
    h, *_ = setup(pg_client, session_factory)
    send_november(pg_client, h)
    pg_client.patch(H, headers=h, json={"closing_day": 10})
    dec = f"{B}/periods/2026/12"
    enter_readings(pg_client, h, dec, read_on="2026-12-03")
    assert pg_client.post(f"{dec}/invoices/generate", headers=h).status_code == 200
    assert pg_client.post(f"{dec}/invoices/send", headers=h).json()["sent"]
    today["day"] = date(2026, 12, 5)  # đã sang kỳ 12 nhưng kỳ 12 đã gửi hóa đơn
    res = pg_client.post(f"{CLOSING}/confirm", headers=h)
    assert res.status_code == 409 and "đầu kỳ sau" in res.json()["detail"]
    assert get(pg_client, h)["closing_day"] == 3


def test_giu_ngay_cu_bo_de_nghi(pg_client, session_factory, today):
    h, *_ = setup(pg_client, session_factory)
    assert pg_client.post(f"{CLOSING}/cancel", headers=h).status_code == 409  # chưa có đề nghị
    send_november(pg_client, h)
    pg_client.patch(H, headers=h, json={"closing_day": 10})
    res = pg_client.post(f"{CLOSING}/cancel", headers=h)
    assert res.status_code == 200
    assert (res.json()["closing_day"], res.json()["pending_closing_day"]) == (3, None)


def test_chi_chu_nha_xac_nhan_nguoi_nha_co_quyen_sua_chi_gui_de_nghi(pg_client, session_factory, today):
    h, *_ = setup(pg_client, session_factory)
    created = pg_client.post(
        "/api/v1/auth/members", headers=h, json={"username": "sua.nha", "display_name": "S"}
    ).json()
    login = pg_client.post("/api/v1/auth/login", json={"login": "sua.nha", "password": created["temporary_password"]})
    token = login.json()["access_token"]
    pg_client.post(
        "/api/v1/auth/change-password",
        headers=bearer(token),
        json={"current_password": created["temporary_password"], "new_password": "mat-khau-moi-1"},
    )
    token = pg_client.post("/api/v1/auth/login", json={"login": "sua.nha", "password": "mat-khau-moi-1"}).json()[
        "access_token"
    ]
    fam = bearer(token)
    pg_client.put(f"/api/v1/auth/members/{created['user_id']}/can-edit?can_edit=true", headers=h)
    send_november(pg_client, h)
    assert pg_client.patch(H, headers=fam, json={"closing_day": 10}).json()["pending_closing_day"] == 10
    assert pg_client.post(f"{CLOSING}/confirm", headers=fam).status_code == 403
    assert pg_client.post(f"{CLOSING}/cancel", headers=fam).status_code == 403
    assert get(pg_client, h)["pending_closing_day"] == 10


def test_ho_khac_khong_thay_va_khong_xac_nhan_duoc(pg_client, session_factory, today, new_owner):
    h, *_ = setup(pg_client, session_factory)
    send_november(pg_client, h)
    pg_client.patch(H, headers=h, json={"closing_day": 10})
    other, _ = new_owner("Nha khac")
    assert get(pg_client, other)["pending_closing_day"] is None
    assert pg_client.post(f"{CLOSING}/confirm", headers=other).status_code == 409  # không có đề nghị của hộ mình
    assert get(pg_client, h)["pending_closing_day"] == 10


def test_nguoi_chua_dang_nhap_bi_chan(pg_client):
    assert pg_client.post(f"{CLOSING}/confirm").status_code in (401, 403)
    assert pg_client.post(f"{CLOSING}/cancel").status_code in (401, 403)


def test_ngay_chot_ngoai_khoang_bi_tu_choi(pg_client, session_factory, today):
    h, *_ = setup(pg_client, session_factory)
    assert pg_client.patch(H, headers=h, json={"closing_day": 32}).status_code == 422
    assert pg_client.patch(H, headers=h, json={"closing_day": 0}).status_code == 422


def test_chon_lai_dung_ngay_dang_dung_thi_bo_de_nghi_va_ghi_nhat_ky(pg_client, session_factory, today):
    from sqlalchemy import select

    from app.models import AuditLog

    h, hid, *_ = setup(pg_client, session_factory)
    send_november(pg_client, h)
    pg_client.patch(H, headers=h, json={"closing_day": 10})
    assert pg_client.patch(H, headers=h, json={"closing_day": 3}).json()["pending_closing_day"] is None
    with session_factory() as db:
        actions = list(db.scalars(select(AuditLog.action).where(AuditLog.household_id == hid)))
    assert "request_closing_day" in actions and "cancel_closing_day" in actions


def test_ky_chi_co_hoa_don_nhap_hoac_da_huy_thi_van_doi_ngay_chot_ngay(pg_client, session_factory, today):
    h, *_ = setup(pg_client, session_factory)
    enter_readings(pg_client, h)
    invoices = pg_client.post(f"{NOV}/invoices/generate", headers=h).json()["invoices"]
    assert invoices and all(i["status"] == "draft" for i in invoices)
    body = pg_client.patch(H, headers=h, json={"closing_day": 10}).json()  # chỉ có nháp
    assert (body["closing_day"], body["pending_closing_day"]) == (10, None)
    for inv in invoices:  # hủy hết nháp rồi đổi tiếp: vẫn đổi ngay
        assert pg_client.post(f"{B}/invoices/{inv['id']}/cancel", headers=h).status_code == 200
    body = pg_client.patch(H, headers=h, json={"closing_day": 12}).json()
    assert (body["closing_day"], body["pending_closing_day"]) == (12, None)
