"""Chạy luồng auth trên Postgres thật. Bỏ qua nếu không đặt TEST_DATABASE_URL.

Ví dụ: TEST_DATABASE_URL=postgresql+psycopg://sotay:mk@127.0.0.1:5433/sotay (DB đã `alembic upgrade head`).
Mỗi test dọn bảng sau khi chạy: CHỈ trỏ vào DB thử, không bao giờ vào DB có dữ liệu thật.
"""

import uuid

from sqlalchemy import text

PREFIX = "/api/v1/auth"
PWD = "matkhau-dai-8"


def h(token):
    return {"Authorization": f"Bearer {token}"}


def test_luong_auth_tren_postgres(pg_client):
    c = pg_client
    phone = "09" + uuid.uuid4().hex[:8]
    tokens = c.post(
        f"{PREFIX}/register", json={"household_name": "Nhà thử", "display_name": "Chủ", "phone": phone, "password": PWD}
    ).json()
    me = c.get(f"{PREFIX}/me", headers=h(tokens["access_token"])).json()
    assert me["memberships"][0]["role"] == "owner"

    assert (
        c.post(
            f"{PREFIX}/register", json={"household_name": "X", "display_name": "Y", "phone": phone, "password": PWD}
        ).status_code
        == 409
    )

    created = c.post(
        f"{PREFIX}/members",
        headers=h(tokens["access_token"]),
        json={"username": "Em.Gai", "display_name": "Em", "can_edit": True},
    )
    assert created.status_code == 201
    temp = created.json()["temporary_password"]
    t2 = c.post(f"{PREFIX}/login", json={"login": "em.gai", "password": temp}).json()
    assert t2["must_change_password"] is True
    assert (
        c.post(
            f"{PREFIX}/members", headers=h(t2["access_token"]), json={"username": "a.b", "display_name": "x"}
        ).status_code
        == 403
    )
    ok = c.post(
        f"{PREFIX}/change-password",
        headers=h(t2["access_token"]),
        json={"current_password": temp, "new_password": "mat-khau-moi-1"},
    )
    assert ok.status_code == 200
    assert c.post(f"{PREFIX}/refresh", json={"refresh_token": t2["refresh_token"]}).status_code == 401

    assert (
        c.put(
            f"{PREFIX}/members/{created.json()['user_id']}/can-edit?can_edit=false", headers=h(tokens["access_token"])
        ).status_code
        == 204
    )


def test_khoa_tam_sau_5_lan_sai_tren_postgres(pg_client):
    c = pg_client
    c.post(f"{PREFIX}/register", json={"household_name": "N", "display_name": "C", "email": "A@B.vn", "password": PWD})
    for _ in range(5):
        assert c.post(f"{PREFIX}/login", json={"login": "a@b.vn", "password": "sai"}).status_code == 401
    assert c.post(f"{PREFIX}/login", json={"login": "A@B.vn", "password": PWD}).status_code == 423


def test_audit_log_ghi_vao_db(pg_client, engine):
    c = pg_client
    tokens = c.post(
        f"{PREFIX}/register", json={"household_name": "N", "display_name": "C", "phone": "0911111111", "password": PWD}
    ).json()
    c.post(f"{PREFIX}/members", headers=h(tokens["access_token"]), json={"username": "x.y", "display_name": "X"})
    with engine.connect() as conn:
        actions = [r[0] for r in conn.execute(text("SELECT action FROM audit_logs ORDER BY id"))]
    assert actions == ["register", "create_member"]
