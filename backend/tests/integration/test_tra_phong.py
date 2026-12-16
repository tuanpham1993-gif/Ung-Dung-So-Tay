"""Báo trả phòng, đề xuất hoàn cọc, chốt trả phòng, du di (FR-ROOM-09, FR-AUTH-05, BR-20, BR-22).

Ngày đặt trong quá khứ để không phụ thuộc hôm nay. Nhà mẫu: báo trước 30 ngày, ở từ 6 tháng.
"""

from sqlalchemy import select

from app.models import AuditLog, Tenancy, TenancyVehicle, User
from tests.integration.conftest import bearer
from tests.integration.test_meters import H
from tests.integration.test_tenancies import T, check_in, setup_house


def house_with_tenant(c, h, start="2025-01-10", rules=True):
    rooms, scooter = setup_house(c, h)
    c.patch(H, headers=h, json={"closing_day": 10})  # cần ngày chốt để lập hóa đơn cuối kỳ
    if rules:
        c.patch(H, headers=h, json={"refund_notice_days": 30, "refund_min_stay_months": 6})
    t = check_in(c, h, rooms["P1"], start_date=start, vehicles=[{"vehicle_type_id": scooter["id"]}]).json()
    return rooms, t


def notice(c, h, tid, d):
    return c.post(f"{T}/{tid}/move-out-notice", headers=h, json={"notice_date": d})


def proposal(c, h, tid, end):
    return c.get(f"{T}/{tid}/refund-proposal", headers=h, params={"end_date": end})


def move_out(c, h, tid, end, **extra):
    return c.post(f"{T}/{tid}/move-out", headers=h, json={"end_date": end, **extra})


def test_o_8_thang_bao_truoc_30_ngay_thi_de_xuat_hoan(pg_client, new_owner):
    h, _ = new_owner()
    _, t = house_with_tenant(pg_client, h)
    assert notice(pg_client, h, t["id"], "2025-08-11").status_code == 200
    p = proposal(pg_client, h, t["id"], "2025-09-10").json()
    assert (p["eligible"], p["notice_days"], p["months_stayed"], p["deposit"]) == (True, 30, 8, 2800000)
    res = move_out(pg_client, h, t["id"], "2025-09-10")
    assert res.status_code == 200, res.text
    body = res.json()["tenancy"]
    assert (body["end_date"], body["refund_decision"], body["refund_waived"]) == ("2025-09-10", "refund", False)
    assert pg_client.get(T, headers=h).json() == []  # phòng trống, nhận được người mới


def test_bao_truoc_10_ngay_thi_khong_hoan(pg_client, new_owner):
    h, _ = new_owner()
    _, t = house_with_tenant(pg_client, h)
    notice(pg_client, h, t["id"], "2025-08-31")
    p = proposal(pg_client, h, t["id"], "2025-09-10").json()
    assert p["eligible"] is False and p["notice_days"] == 10 and len(p["reasons"]) == 1
    assert move_out(pg_client, h, t["id"], "2025-09-10").json()["tenancy"]["refund_decision"] == "no_refund"


def test_o_4_thang_du_bao_truoc_30_ngay_van_khong_hoan(pg_client, new_owner):
    h, _ = new_owner()
    _, t = house_with_tenant(pg_client, h)
    notice(pg_client, h, t["id"], "2025-04-10")
    p = proposal(pg_client, h, t["id"], "2025-05-10").json()
    assert (p["eligible"], p["months_stayed"]) == (False, 4)


def test_du_di_phai_co_ghi_chu_va_ghi_audit_log(pg_client, new_owner, session_factory):
    h, hid = new_owner()
    _, t = house_with_tenant(pg_client, h)
    notice(pg_client, h, t["id"], "2025-08-26")  # báo trước 15 ngày
    assert move_out(pg_client, h, t["id"], "2025-09-10", waived=True).status_code == 422
    assert move_out(pg_client, h, t["id"], "2025-09-10", waived=True, note="   ").status_code == 422
    res = move_out(pg_client, h, t["id"], "2025-09-10", waived=True, note="Chuyển công tác gấp")
    assert res.status_code == 200, res.text
    body = res.json()["tenancy"]
    assert (body["refund_decision"], body["refund_waived"], body["refund_note"]) == (
        "refund",
        True,
        "Chuyển công tác gấp",
    )
    with session_factory() as db:
        log = db.scalars(select(AuditLog).where(AuditLog.household_id == hid, AuditLog.action == "move_out")).one()
        assert log.after_value["refund_waived"] is True and log.after_value["eligible"] is False
        vehicles = db.scalars(select(TenancyVehicle).where(TenancyVehicle.tenancy_id == t["id"])).all()
        assert all(v.end_date is not None for v in vehicles)


def test_du_dieu_kien_thi_khong_du_di(pg_client, new_owner):
    h, _ = new_owner()
    _, t = house_with_tenant(pg_client, h)
    notice(pg_client, h, t["id"], "2025-08-11")
    assert move_out(pg_client, h, t["id"], "2025-09-10", waived=True, note="x").status_code == 422


def test_bam_chot_hai_lan_thi_lan_sau_bao_409(pg_client, new_owner):
    h, _ = new_owner()
    _, t = house_with_tenant(pg_client, h)
    notice(pg_client, h, t["id"], "2025-08-11")
    assert move_out(pg_client, h, t["id"], "2025-09-10").status_code == 200
    assert move_out(pg_client, h, t["id"], "2025-09-10").status_code == 409
    assert notice(pg_client, h, t["id"], "2025-08-12").status_code == 409


def test_ngay_sai_bi_tu_choi(pg_client, new_owner):
    h, _ = new_owner()
    _, t = house_with_tenant(pg_client, h)
    assert notice(pg_client, h, t["id"], "2025-01-09").status_code == 422  # trước ngày vào ở
    assert notice(pg_client, h, t["id"], "2099-01-01").status_code == 422  # sau hôm nay
    assert move_out(pg_client, h, t["id"], "2025-09-10").status_code == 409  # chưa ghi ngày báo
    notice(pg_client, h, t["id"], "2025-08-11")
    assert proposal(pg_client, h, t["id"], "2025-08-10").status_code == 422  # trả trước ngày báo
    assert move_out(pg_client, h, t["id"], "2099-01-01").status_code == 422  # chưa tới ngày trả
    assert notice(pg_client, h, t["id"], "khong-phai-ngay").status_code == 422


def test_ho_chua_cai_dieu_kien_hoan_coc(pg_client, new_owner):
    h, _ = new_owner()
    _, t = house_with_tenant(pg_client, h, rules=False)
    notice(pg_client, h, t["id"], "2025-08-11")
    res = proposal(pg_client, h, t["id"], "2025-09-10")
    assert res.status_code == 409 and "chưa cài" in res.json()["detail"]


def test_ho_khac_khong_tra_phong_duoc(pg_client, new_owner):
    a, _ = new_owner("A")
    b, _ = new_owner("B")
    _, t = house_with_tenant(pg_client, a)
    assert notice(pg_client, b, t["id"], "2025-08-11").status_code == 404
    assert proposal(pg_client, b, t["id"], "2025-09-10").status_code == 404
    assert move_out(pg_client, b, t["id"], "2025-09-10").status_code == 404


def test_nguoi_nha_chi_xem_khong_chot_duoc(pg_client, new_owner):
    h, hid = new_owner()
    _, t = house_with_tenant(pg_client, h)
    notice(pg_client, h, t["id"], "2025-08-11")
    created = pg_client.post(
        "/api/v1/auth/members", headers=h, json={"username": "em.xem", "display_name": "Em", "can_edit": False}
    ).json()
    tokens = pg_client.post(
        "/api/v1/auth/login", json={"login": "em.xem", "password": created["temporary_password"]}
    ).json()
    changed = pg_client.post(
        "/api/v1/auth/change-password",
        headers=bearer(tokens["access_token"], hid),
        json={"current_password": created["temporary_password"], "new_password": "mat-khau-moi-1"},
    ).json()
    viewer = bearer(changed["access_token"], hid)
    assert proposal(pg_client, viewer, t["id"], "2025-09-10").status_code == 200
    assert notice(pg_client, viewer, t["id"], "2025-08-12").status_code == 403
    assert move_out(pg_client, viewer, t["id"], "2025-09-10").status_code == 403


def test_tra_phong_khoa_tai_khoan_nguoi_thue(pg_client, new_owner, session_factory):
    h, hid = new_owner()
    _, t = house_with_tenant(pg_client, h)
    with session_factory() as db:  # gắn tài khoản người thuê (FR-AUTH-03 chưa có API cấp)
        user = User(username=f"thue.{t['id']}", display_name="Long", password_hash="x")
        db.add(user)
        db.flush()
        db.get(Tenancy, t["id"]).user_id = user.id
        uid, ver = user.id, user.token_version or 0
        db.commit()
    notice(pg_client, h, t["id"], "2025-08-11")
    assert move_out(pg_client, h, t["id"], "2025-09-10").status_code == 200
    with session_factory() as db:
        user = db.get(User, uid)
        assert user.status == "locked" and user.token_version == ver + 1
