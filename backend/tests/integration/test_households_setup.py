"""Thiết lập nhà trên Postgres thật: chu kỳ, cấu trúc, phòng, loại xe, phân quyền, cách ly hộ (FR-SET-01,02,06,07,09)."""

from tests.integration.conftest import bearer

BASE = "/api/v1/households/current"


def structure_two_levels():
    return {
        "buildings": [
            {
                "name": None,
                "floors": [{"name": f"Lầu {i}", "rooms": [{"code": f"P{i}{j}"} for j in (1, 2)]} for i in (1, 2)],
            }
        ]
    }


def test_cai_dat_chu_ky_khong_co_gia_tri_mac_dinh_cua_nha_nao(pg_client, new_owner):
    h, _ = new_owner()
    s = pg_client.get(BASE, headers=h).json()
    assert s["closing_day"] is None and s["due_days"] is None and s["refund_notice_days"] is None
    assert (
        s["prepaid_refund_mode"] == "refund_by_days"
        and s["rounding"] == "none"
        and s["utility_variance_mode"] == "owner_bears"
    )
    assert s["setup_completed"] is False


def test_sua_chu_ky_va_dieu_kien_hoan_coc(pg_client, new_owner, engine):
    h, hid = new_owner()
    res = pg_client.patch(
        BASE,
        headers=h,
        json={
            "closing_day": 5,
            "due_days": 3,
            "reminder_day": 8,
            "utility_bill_reminder_day": 28,
            "rounding": "total",
            "prepaid_refund_mode": "no_refund",
            "refund_notice_days": 30,
            "refund_min_stay_months": 6,
            "electricity_max_unit_price": 4000,
            "bank_code": "TPB",
            "bank_account_no": "123",
            "bank_account_name": "A",
        },
    )
    assert res.status_code == 200, res.text
    body = res.json()
    assert (body["closing_day"], body["refund_notice_days"], body["rounding"]) == (5, 30, "total")
    # xóa một giá trị bằng null
    assert pg_client.patch(BASE, headers=h, json={"reminder_day": None}).json()["reminder_day"] is None


def test_gia_tri_khong_hop_le_bi_tu_choi(pg_client, new_owner):
    h, _ = new_owner()
    assert pg_client.patch(BASE, headers=h, json={"closing_day": 32}).status_code == 422
    assert pg_client.patch(BASE, headers=h, json={"rounding": "bat-ky"}).status_code == 422
    assert pg_client.patch(BASE, headers=h, json={"due_days": 61}).status_code == 422
    assert pg_client.patch(BASE, headers=h, json={"name": None}).status_code == 422


def test_sinh_cau_truc_hai_cap_va_an_cap_khong_dung(pg_client, new_owner):
    h, _ = new_owner()
    res = pg_client.post(f"{BASE}/structure/bulk", headers=h, json=structure_two_levels())
    assert res.status_code == 201, res.text
    st = res.json()
    assert st["buildings"] == [] and len(st["floors"]) == 2 and len(st["rooms"]) == 4
    assert all(r["building_id"] is None and r["floor_id"] is not None for r in st["rooms"])


def test_day_tro_mot_tang_khong_co_lau(pg_client, new_owner):
    h, _ = new_owner()
    body = {
        "buildings": [{"name": None, "floors": [{"name": None, "rooms": [{"code": f"R{i}"} for i in range(1, 13)]}]}]
    }
    st = pg_client.post(f"{BASE}/structure/bulk", headers=h, json=body).json()
    assert st["buildings"] == [] and st["floors"] == [] and len(st["rooms"]) == 12


def test_khu_hai_day(pg_client, new_owner):
    h, _ = new_owner()
    body = {
        "buildings": [
            {"name": "Dãy A", "floors": [{"name": None, "rooms": [{"code": f"A{i}"} for i in range(1, 9)]}]},
            {"name": "Dãy B", "floors": [{"name": None, "rooms": [{"code": f"B{i}"} for i in range(1, 7)]}]},
        ]
    }
    st = pg_client.post(f"{BASE}/structure/bulk", headers=h, json=body).json()
    assert [b["name"] for b in st["buildings"]] == ["Dãy A", "Dãy B"] and len(st["rooms"]) == 14


def test_ma_phong_trung_bi_tu_choi(pg_client, new_owner):
    h, _ = new_owner()
    pg_client.post(f"{BASE}/structure/bulk", headers=h, json=structure_two_levels())
    assert pg_client.post(f"{BASE}/rooms", headers=h, json={"code": "P11"}).status_code == 409
    dup = {"buildings": [{"name": None, "floors": [{"name": None, "rooms": [{"code": "X"}, {"code": "X"}]}]}]}
    assert pg_client.post(f"{BASE}/structure/bulk", headers=h, json=dup).status_code == 400


def test_doi_ten_loai_phong_them_bot_phong(pg_client, new_owner):
    h, _ = new_owner()
    st = pg_client.post(f"{BASE}/structure/bulk", headers=h, json=structure_two_levels()).json()
    room = st["rooms"][0]
    res = pg_client.patch(f"{BASE}/rooms/{room['id']}", headers=h, json={"code": "Phòng 1", "type": "family"})
    assert res.status_code == 200 and res.json()["code"] == "Phòng 1" and res.json()["type"] == "family"
    new = pg_client.post(f"{BASE}/rooms", headers=h, json={"code": "P99", "floor_id": st["floors"][1]["id"]}).json()
    assert new["floor_id"] == st["floors"][1]["id"]
    assert pg_client.delete(f"{BASE}/rooms/{new['id']}", headers=h).status_code == 204
    assert len(pg_client.get(f"{BASE}/structure", headers=h).json()["rooms"]) == 4


def test_chuyen_phong_sang_lau_cua_day_khac_cap_nhat_day(pg_client, new_owner):
    h, _ = new_owner()
    a = pg_client.post(f"{BASE}/buildings", headers=h, json={"name": "A"}).json()
    b = pg_client.post(f"{BASE}/buildings", headers=h, json={"name": "B"}).json()
    fa = pg_client.post(f"{BASE}/floors", headers=h, json={"name": "T1", "building_id": a["id"]}).json()
    fb = pg_client.post(f"{BASE}/floors", headers=h, json={"name": "T1", "building_id": b["id"]}).json()
    room = pg_client.post(f"{BASE}/rooms", headers=h, json={"code": "R1", "floor_id": fa["id"]}).json()
    assert room["building_id"] == a["id"]
    moved = pg_client.patch(f"{BASE}/rooms/{room['id']}", headers=h, json={"floor_id": fb["id"]}).json()
    assert moved["building_id"] == b["id"] and moved["floor_id"] == fb["id"]
    # lầu không thuộc dãy đã chọn
    bad = pg_client.post(f"{BASE}/rooms", headers=h, json={"code": "R2", "floor_id": fa["id"], "building_id": b["id"]})
    assert bad.status_code == 400


def test_khong_xoa_day_lau_con_phong(pg_client, new_owner):
    h, _ = new_owner()
    a = pg_client.post(f"{BASE}/buildings", headers=h, json={"name": "A"}).json()
    f = pg_client.post(f"{BASE}/floors", headers=h, json={"name": "T1", "building_id": a["id"]}).json()
    pg_client.post(f"{BASE}/rooms", headers=h, json={"code": "R1", "floor_id": f["id"]})
    assert pg_client.delete(f"{BASE}/floors/{f['id']}", headers=h).status_code == 409
    assert pg_client.delete(f"{BASE}/buildings/{a['id']}", headers=h).status_code == 409


def test_hoan_tat_thiet_lap_can_co_phong(pg_client, new_owner):
    h, _ = new_owner()
    assert pg_client.post(f"{BASE}/complete-setup", headers=h).status_code == 400
    pg_client.post(f"{BASE}/structure/bulk", headers=h, json=structure_two_levels())
    assert pg_client.post(f"{BASE}/complete-setup", headers=h).json()["setup_completed"] is True


def test_loai_xe_do_ho_tu_dat(pg_client, new_owner):
    h, _ = new_owner()
    assert pg_client.get(f"{BASE}/vehicle-types", headers=h).json() == []
    tay_ga = pg_client.post(f"{BASE}/vehicle-types", headers=h, json={"name": "Xe tay ga", "monthly_price": 250_000})
    assert tay_ga.status_code == 201
    pg_client.post(f"{BASE}/vehicle-types", headers=h, json={"name": "Xe đạp", "monthly_price": 0})
    assert (
        pg_client.post(f"{BASE}/vehicle-types", headers=h, json={"name": "Xe tay ga", "monthly_price": 1}).status_code
        == 409
    )
    assert (
        pg_client.post(f"{BASE}/vehicle-types", headers=h, json={"name": "Âm", "monthly_price": -1}).status_code == 422
    )
    upd = pg_client.patch(f"{BASE}/vehicle-types/{tay_ga.json()['id']}", headers=h, json={"monthly_price": 300_000})
    assert upd.json()["monthly_price"] == 300_000
    assert [v["name"] for v in pg_client.get(f"{BASE}/vehicle-types", headers=h).json()] == ["Xe tay ga", "Xe đạp"]


def test_nguoi_nha_chi_xem_khi_khong_co_quyen_sua(pg_client, new_owner):
    h, hid = new_owner()
    pg_client.post(f"{BASE}/structure/bulk", headers=h, json=structure_two_levels())
    created = pg_client.post(
        "/api/v1/auth/members", headers=h, json={"username": "xem.nha", "display_name": "X"}
    ).json()
    login = pg_client.post(
        "/api/v1/auth/login", json={"login": "xem.nha", "password": created["temporary_password"]}
    ).json()
    t = login["access_token"]
    pg_client.post(
        "/api/v1/auth/change-password",
        headers=bearer(t),
        json={"current_password": created["temporary_password"], "new_password": "mat-khau-moi-1"},
    )
    t = pg_client.post("/api/v1/auth/login", json={"login": "xem.nha", "password": "mat-khau-moi-1"}).json()[
        "access_token"
    ]
    fam = bearer(t)
    assert pg_client.get(f"{BASE}/structure", headers=fam).status_code == 200  # xem được
    assert pg_client.patch(BASE, headers=fam, json={"closing_day": 1}).status_code == 403
    assert pg_client.post(f"{BASE}/rooms", headers=fam, json={"code": "Z"}).status_code == 403
    # cấp quyền sửa thì được
    pg_client.put(f"/api/v1/auth/members/{created['user_id']}/can-edit?can_edit=true", headers=h)
    assert pg_client.patch(BASE, headers=fam, json={"closing_day": 1}).status_code == 200


def test_ho_nay_khong_thay_va_khong_sua_duoc_ho_khac(pg_client, new_owner):
    ha, _ = new_owner("A")
    hb, hid_b = new_owner("B")
    pg_client.post(f"{BASE}/structure/bulk", headers=hb, json=structure_two_levels())
    rooms_b = pg_client.get(f"{BASE}/structure", headers=hb).json()["rooms"]
    assert pg_client.get(f"{BASE}/structure", headers=ha).json()["rooms"] == []  # không thấy phòng hộ B
    # sửa/xóa phòng của hộ B bằng tài khoản hộ A → 404
    assert pg_client.patch(f"{BASE}/rooms/{rooms_b[0]['id']}", headers=ha, json={"code": "hack"}).status_code == 404
    assert pg_client.delete(f"{BASE}/rooms/{rooms_b[0]['id']}", headers=ha).status_code == 404
    # gửi X-Household-Id của hộ B → 404
    sneaky = {**ha, "X-Household-Id": str(hid_b)}
    assert pg_client.get(f"{BASE}/structure", headers=sneaky).status_code == 404
    # tạo phòng ở lầu của hộ B → 404
    floor_b = pg_client.get(f"{BASE}/structure", headers=hb).json()["floors"][0]["id"]
    assert pg_client.post(f"{BASE}/rooms", headers=ha, json={"code": "X1", "floor_id": floor_b}).status_code == 404
