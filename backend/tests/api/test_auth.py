"""FR-AUTH-01..04, NFR-04 và phân quyền SRS mục 4 (phần đã có bảng)."""

from datetime import UTC, datetime, timedelta

from app.api.deps import require_can_edit, require_system_admin
from app.core.security import create_access_token, create_refresh_token

PREFIX = "/api/v1/auth"
PWD = "matkhau-dai-8"


def auth(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def register(client, phone="0900000001", household="Nhà A") -> dict:
    res = client.post(
        f"{PREFIX}/register",
        json={"household_name": household, "display_name": "Chủ nhà", "phone": phone, "password": PWD},
    )
    assert res.status_code == 201, res.text
    return res.json()


def test_dang_ky_tao_ho_va_chu_nha(client, repo):
    tokens = register(client)
    me = client.get(f"{PREFIX}/me", headers=auth(tokens["access_token"])).json()
    assert me["memberships"][0]["role"] == "owner"
    assert me["memberships"][0]["can_edit"] is True
    assert any(a["action"] == "register" for a in repo.audit)


def test_dang_ky_trung_so_dien_thoai(client):
    register(client)
    res = client.post(
        f"{PREFIX}/register", json={"household_name": "B", "display_name": "X", "phone": "0900000001", "password": PWD}
    )
    assert res.status_code == 409


def test_dang_ky_can_dien_thoai_hoac_email_va_mat_khau_du_dai(client):
    base = {"household_name": "B", "display_name": "X"}
    assert client.post(f"{PREFIX}/register", json={**base, "password": PWD}).status_code == 422
    assert client.post(f"{PREFIX}/register", json={**base, "phone": "0911", "password": "ngan"}).status_code == 422


def test_dang_nhap_dung_va_sai(client):
    register(client)
    ok = client.post(f"{PREFIX}/login", json={"login": "0900000001", "password": PWD})
    assert ok.status_code == 200 and ok.json()["access_token"]
    bad = client.post(f"{PREFIX}/login", json={"login": "0900000001", "password": "sai-mat-khau"})
    assert bad.status_code == 401
    unknown = client.post(f"{PREFIX}/login", json={"login": "khong-co", "password": PWD})
    assert unknown.status_code == 401 and unknown.json() == bad.json()  # không lộ tài khoản có tồn tại


def test_dang_nhap_sai_5_lan_bi_khoa_tam(client, repo):
    register(client)
    for _ in range(5):
        assert client.post(f"{PREFIX}/login", json={"login": "0900000001", "password": "sai"}).status_code == 401
    res = client.post(f"{PREFIX}/login", json={"login": "0900000001", "password": PWD})
    assert res.status_code == 423  # đúng mật khẩu vẫn bị khóa tạm
    user = repo.find_user_by_login("0900000001")
    user.locked_until = datetime.now(UTC) - timedelta(seconds=1)  # hết hạn khóa
    assert client.post(f"{PREFIX}/login", json={"login": "0900000001", "password": PWD}).status_code == 200


def test_tai_khoan_bi_khoa_khong_dang_nhap_duoc(client, repo):
    register(client)
    repo.find_user_by_login("0900000001").status = "locked"
    res = client.post(f"{PREFIX}/login", json={"login": "0900000001", "password": PWD})
    assert res.status_code == 403


def test_khong_co_token_hoac_token_sai(client):
    assert client.get(f"{PREFIX}/me").status_code == 401
    assert client.get(f"{PREFIX}/me", headers=auth("khong-phai-token")).status_code == 401


def test_refresh_token_khong_dung_lam_access_token(client):
    tokens = register(client)
    assert client.get(f"{PREFIX}/me", headers=auth(tokens["refresh_token"])).status_code == 401


def test_dang_xuat_thu_hoi_refresh_token(client):
    tokens = register(client)
    assert client.post(f"{PREFIX}/refresh", json={"refresh_token": tokens["refresh_token"]}).status_code == 200
    assert client.post(f"{PREFIX}/logout", headers=auth(tokens["access_token"])).status_code == 204
    assert client.post(f"{PREFIX}/refresh", json={"refresh_token": tokens["refresh_token"]}).status_code == 401


def test_cap_tai_khoan_nguoi_nha_va_bat_doi_mat_khau(client, repo):
    owner = register(client)
    res = client.post(
        f"{PREFIX}/members",
        headers=auth(owner["access_token"]),
        json={"username": "Em.Gai", "display_name": "Em gái", "can_edit": True},
    )
    assert res.status_code == 201
    temp = res.json()["temporary_password"]
    assert res.json()["username"] == "em.gai"

    tokens = client.post(f"{PREFIX}/login", json={"login": "em.gai", "password": temp}).json()
    assert tokens["must_change_password"] is True
    h = auth(tokens["access_token"])
    # FR-AUTH-04: chưa đổi mật khẩu thì API khác trả 403, nhưng /me và đổi mật khẩu vẫn dùng được
    assert client.post(f"{PREFIX}/members", headers=h, json={"username": "x.y", "display_name": "x"}).status_code == 403
    assert client.get(f"{PREFIX}/me", headers=h).status_code == 200
    changed = client.post(
        f"{PREFIX}/change-password", headers=h, json={"current_password": temp, "new_password": "mat-khau-moi-1"}
    )
    assert changed.status_code == 200 and changed.json()["must_change_password"] is False
    # refresh token cũ (trước khi đổi) bị thu hồi
    assert client.post(f"{PREFIX}/refresh", json={"refresh_token": tokens["refresh_token"]}).status_code == 401
    assert any(a["action"] == "create_member" for a in repo.audit)


def test_nguoi_nha_khong_duoc_cap_tai_khoan(client):
    owner = register(client)
    temp = client.post(
        f"{PREFIX}/members",
        headers=auth(owner["access_token"]),
        json={"username": "em.gai", "display_name": "Em", "can_edit": True},
    ).json()["temporary_password"]
    family = client.post(f"{PREFIX}/login", json={"login": "em.gai", "password": temp}).json()
    client.post(
        f"{PREFIX}/change-password",
        headers=auth(family["access_token"]),
        json={"current_password": temp, "new_password": "mat-khau-moi-1"},
    )
    fresh = client.post(f"{PREFIX}/login", json={"login": "em.gai", "password": "mat-khau-moi-1"}).json()
    res = client.post(
        f"{PREFIX}/members", headers=auth(fresh["access_token"]), json={"username": "khac", "display_name": "Khác"}
    )
    assert res.status_code == 403  # chỉ chủ nhà cấp tài khoản (SRS mục 4)


def test_chu_nha_ho_a_khong_doc_duoc_ho_b(client, repo):
    a = register(client, phone="0900000001", household="A")
    register(client, phone="0900000002", household="B")
    b_household = next(h.id for h in repo.households.values() if h.name == "B")
    res = client.post(
        f"{PREFIX}/members",
        headers={**auth(a["access_token"]), "X-Household-Id": str(b_household)},
        json={"username": "xam.nhap", "display_name": "X"},
    )
    assert res.status_code == 404  # hộ khác: 404, không lộ sự tồn tại


def test_cap_quyen_sua_cho_nguoi_nha_ghi_audit(client, repo):
    owner = register(client)
    created = client.post(
        f"{PREFIX}/members", headers=auth(owner["access_token"]), json={"username": "em.gai", "display_name": "Em"}
    ).json()
    res = client.put(
        f"{PREFIX}/members/{created['user_id']}/can-edit?can_edit=true", headers=auth(owner["access_token"])
    )
    assert res.status_code == 204
    assert repo.memberships[-1].can_edit is True
    assert any(a["action"] == "set_can_edit" and a["after"] == {"can_edit": True} for a in repo.audit)


def test_khong_doi_quyen_cua_chu_nha(client):
    owner = register(client)
    me = client.get(f"{PREFIX}/me", headers=auth(owner["access_token"])).json()
    res = client.put(f"{PREFIX}/members/{me['id']}/can-edit?can_edit=false", headers=auth(owner["access_token"]))
    assert res.status_code == 403


# --- Dependency dùng chung cho API của các module khác (bảng sổ tay SRS mục 4) ---


def _probe_app():
    from fastapi import Depends, FastAPI

    from app.core.errors import AppError
    from app.main import handle_app_error

    probe = FastAPI()
    probe.add_exception_handler(AppError, handle_app_error)

    @probe.get("/edit")
    def edit(ctx=Depends(require_can_edit)):
        return {"household_id": ctx.household_id}

    @probe.get("/admin")
    def admin(user=Depends(require_system_admin)):
        return {"id": user.id}

    return probe


def test_require_can_edit_theo_vai_tro(repo):
    from fastapi.testclient import TestClient

    from app.api.deps import get_auth_repository

    probe = _probe_app()
    probe.dependency_overrides[get_auth_repository] = lambda: repo
    c = TestClient(probe)
    h = repo.add_household("A")
    owner = repo.add_user(display_name="Chủ", phone="1", password_hash="x")
    viewer = repo.add_user(display_name="Xem", username="xem", password_hash="x")
    editor = repo.add_user(display_name="Sửa", username="sua", password_hash="x")
    repo.add_membership(owner.id, h.id, "owner", True)
    repo.add_membership(viewer.id, h.id, "family", False)
    repo.add_membership(editor.id, h.id, "family", True)

    def get(user):
        return c.get("/edit", headers=auth(create_access_token(user.id)))

    assert get(owner).status_code == 200
    assert get(editor).status_code == 200
    assert get(viewer).status_code == 403  # người nhà không có can_edit
    assert get(editor).json()["household_id"] == h.id


def test_quan_tri_he_thong_khong_co_quyen_trong_ho(repo):
    from fastapi.testclient import TestClient

    from app.api.deps import get_auth_repository

    probe = _probe_app()
    probe.dependency_overrides[get_auth_repository] = lambda: repo
    c = TestClient(probe)
    h = repo.add_household("A")
    admin = repo.add_user(display_name="QT", username="qt", password_hash="x", is_system_admin=True)
    normal = repo.add_user(display_name="Thường", username="th", password_hash="x")
    repo.add_membership(normal.id, h.id, "owner", True)
    assert c.get("/admin", headers=auth(create_access_token(admin.id))).status_code == 200
    assert c.get("/admin", headers=auth(create_access_token(normal.id))).status_code == 403
    # quản trị không thuộc hộ nào → không vào được API của hộ (BR-10)
    assert c.get("/edit", headers=auth(create_access_token(admin.id))).status_code == 403


def test_refresh_token_mang_phien_ban():
    from app.core.security import decode_token

    assert decode_token(create_refresh_token(1, 3), "refresh")["ver"] == 3


def test_so_dien_thoai_dang_nhap_duoc_o_moi_dinh_dang(client):
    register(client, phone="090 123 4567")
    for login in ("0901234567", "090 123 4567", "+84901234567", "090.123.4567", "84901234567"):
        res = client.post(f"{PREFIX}/login", json={"login": login, "password": PWD})
        assert res.status_code == 200, login


def test_dang_ky_trung_so_dien_thoai_khac_dinh_dang(client):
    register(client, phone="0901234567")
    res = client.post(
        f"{PREFIX}/register",
        json={"household_name": "B", "display_name": "X", "phone": "+84 901 234 567", "password": PWD},
    )
    assert res.status_code == 409
