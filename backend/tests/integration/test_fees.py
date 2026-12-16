"""Bảng phí trên Postgres thật: khoản phí, giá 3 cấp, lịch sử giá, bật/tắt theo phòng, sao chép (FR-SET-03,04,08)."""

from tests.integration.conftest import bearer

H = "/api/v1/households/current"
F = "/api/v1/fees"


def make_house(c, h):
    body = {
        "buildings": [
            {
                "name": None,
                "floors": [
                    {"name": "Lầu 1", "rooms": [{"code": "P11"}, {"code": "P12"}]},
                    {"name": "Lầu 2", "rooms": [{"code": "P21"}, {"code": "P22"}]},
                ],
            }
        ]
    }
    st = c.post(f"{H}/structure/bulk", headers=h, json=body).json()
    return {r["code"]: r for r in st["rooms"]}, {f["name"]: f for f in st["floors"]}


def fee(c, h, **kw):
    body = {"name": "Tiền phòng", "calc_method": "per_room", "is_rent": True, "prorate": True, **kw}
    res = c.post(F, headers=h, json=body)
    assert res.status_code == 201, res.text
    return res.json()


def price_of(c, h, fid, room_id, period="2026-12-01"):
    rows = c.get(f"{F}/{fid}/resolved", headers=h, params={"period": period}).json()
    return next(r for r in rows if r["room_id"] == room_id)


def test_tao_khoan_phi_va_gia_chung(pg_client, new_owner):
    h, _ = new_owner()
    rent = fee(pg_client, h, unit_price=2_000_000, effective_from="2026-01-15")
    assert rent["current_unit_price"] == 2_000_000 and rent["is_rent"] is True
    prices = pg_client.get(f"{F}/{rent['id']}/prices", headers=h).json()
    assert prices[0]["effective_from"] == "2026-01-01"  # luôn về ngày đầu kỳ


def test_rang_buoc_cach_tinh(pg_client, new_owner):
    h, _ = new_owner()
    post = lambda **kw: pg_client.post(F, headers=h, json={"name": "x", **kw}).status_code  # noqa: E731
    assert post(calc_method="meter") == 422  # thiếu loại đồng hồ
    assert post(calc_method="utility_bill_split", meter_type="water") == 422
    assert post(calc_method="per_room", meter_type="electric") == 422
    assert post(calc_method="fixed", is_rent=True) == 422
    assert post(calc_method="per_vehicle", unit_price=5) == 422  # giá xe nằm ở loại xe
    assert post(calc_method="floor-sai") == 422
    assert post(calc_method="fixed", scope_type="floor") == 422  # thiếu lầu
    assert post(calc_method="fixed", unit_price=-1) == 422


def test_chi_mot_khoan_tien_phong_va_ten_khong_trung(pg_client, new_owner):
    h, _ = new_owner()
    fee(pg_client, h)
    assert (
        pg_client.post(
            F, headers=h, json={"name": "Phòng khác", "calc_method": "per_room", "is_rent": True}
        ).status_code
        == 409
    )
    assert pg_client.post(F, headers=h, json={"name": "Tiền phòng", "calc_method": "fixed"}).status_code == 409


def test_gia_3_cap_phong_ghi_de_lau_ghi_de_chung(pg_client, new_owner):
    h, _ = new_owner()
    rooms, floors = make_house(pg_client, h)
    rent = fee(pg_client, h, unit_price=2_000_000, effective_from="2026-01-01")
    fid = rent["id"]
    assert (
        pg_client.put(
            f"{F}/{fid}/prices",
            headers=h,
            json={"unit_price": 2_400_000, "effective_from": "2026-01-01", "floor_id": floors["Lầu 2"]["id"]},
        ).status_code
        == 200
    )
    assert (
        pg_client.put(
            f"{F}/{fid}/prices",
            headers=h,
            json={"unit_price": 3_000_000, "effective_from": "2026-01-01", "room_ids": [rooms["P22"]["id"]]},
        ).status_code
        == 200
    )
    assert price_of(pg_client, h, fid, rooms["P11"]["id"]) == {
        "room_id": rooms["P11"]["id"],
        "applies": True,
        "unit_price": 2_000_000,
        "level": "household",
    }
    assert price_of(pg_client, h, fid, rooms["P21"]["id"])["unit_price"] == 2_400_000
    assert price_of(pg_client, h, fid, rooms["P21"]["id"])["level"] == "floor"
    assert price_of(pg_client, h, fid, rooms["P22"]["id"])["unit_price"] == 3_000_000
    assert price_of(pg_client, h, fid, rooms["P22"]["id"])["level"] == "room"


def test_ap_dung_hang_loat_cho_nhieu_phong(pg_client, new_owner):
    h, _ = new_owner()
    rooms, _ = make_house(pg_client, h)
    rent = fee(pg_client, h)
    ids = [rooms["P11"]["id"], rooms["P12"]["id"], rooms["P21"]["id"]]
    saved = pg_client.put(
        f"{F}/{rent['id']}/prices",
        headers=h,
        json={"unit_price": 1_800_000, "effective_from": "2026-01-01", "room_ids": ids},
    ).json()
    assert sorted(p["room_id"] for p in saved) == sorted(ids)
    assert price_of(pg_client, h, rent["id"], rooms["P22"]["id"])["unit_price"] is None  # phòng còn lại chưa có giá


def test_doi_gia_tu_ky_sau_ky_truoc_khong_doi(pg_client, new_owner):
    h, _ = new_owner()
    rooms, _ = make_house(pg_client, h)
    elec = fee(
        pg_client,
        h,
        name="Điện",
        calc_method="meter",
        meter_type="electric",
        is_rent=False,
        prorate=False,
        unit_price=3_500,
        effective_from="2026-01-01",
    )
    pg_client.put(f"{F}/{elec['id']}/prices", headers=h, json={"unit_price": 4_000, "effective_from": "2027-01-20"})
    room = rooms["P11"]["id"]
    assert price_of(pg_client, h, elec["id"], room, "2026-12-01")["unit_price"] == 3_500
    assert price_of(pg_client, h, elec["id"], room, "2027-01-01")["unit_price"] == 4_000
    history = pg_client.get(f"{F}/{elec['id']}/prices", headers=h).json()
    assert [p["unit_price"] for p in history] == [4_000, 3_500]  # lịch sử giữ đủ


def test_dat_lai_gia_cung_ky_ghi_de_va_xoa_gia_rieng(pg_client, new_owner):
    h, _ = new_owner()
    rooms, _ = make_house(pg_client, h)
    rent = fee(pg_client, h, unit_price=2_000_000, effective_from="2026-01-01")
    room = rooms["P11"]["id"]
    first = pg_client.put(
        f"{F}/{rent['id']}/prices",
        headers=h,
        json={"unit_price": 2_500_000, "effective_from": "2026-01-01", "room_ids": [room]},
    ).json()[0]
    again = pg_client.put(
        f"{F}/{rent['id']}/prices",
        headers=h,
        json={"unit_price": 2_600_000, "effective_from": "2026-01-01", "room_ids": [room]},
    ).json()[0]
    assert first["id"] == again["id"] and again["unit_price"] == 2_600_000
    # bỏ giá riêng → về giá chung
    assert pg_client.delete(f"{F}/{rent['id']}/prices/{again['id']}", headers=h).status_code == 204
    assert price_of(pg_client, h, rent["id"], room)["unit_price"] == 2_000_000
    # giá chung đã hiệu lực thì không xóa được
    common = next(p for p in pg_client.get(f"{F}/{rent['id']}/prices", headers=h).json() if p["room_id"] is None)
    assert pg_client.delete(f"{F}/{rent['id']}/prices/{common['id']}", headers=h).status_code == 409


def test_khoan_phi_theo_xe_va_hoa_don_dien_luc_khong_co_gia_rieng(pg_client, new_owner):
    h, _ = new_owner()
    veh = fee(pg_client, h, name="Giữ xe", calc_method="per_vehicle", is_rent=False)
    bill = fee(
        pg_client,
        h,
        name="Điện (hóa đơn)",
        calc_method="utility_bill_split",
        meter_type="electric",
        is_rent=False,
        prorate=False,
    )
    for f in (veh, bill):
        assert (
            pg_client.put(
                f"{F}/{f['id']}/prices", headers=h, json={"unit_price": 1, "effective_from": "2026-01-01"}
            ).status_code
            == 400
        )


def test_pham_vi_lau_va_bat_tat_theo_phong(pg_client, new_owner):
    h, _ = new_owner()
    rooms, floors = make_house(pg_client, h)
    wifi = fee(
        pg_client,
        h,
        name="Wifi",
        is_rent=False,
        scope_type="floor",
        floor_id=floors["Lầu 2"]["id"],
        unit_price=50_000,
        effective_from="2026-01-01",
    )
    assert price_of(pg_client, h, wifi["id"], rooms["P11"]["id"])["applies"] is False
    assert price_of(pg_client, h, wifi["id"], rooms["P21"]["id"])["applies"] is True

    # tắt riêng một phòng trong phạm vi; bật riêng một phòng ngoài phạm vi
    def set_flag(room, enabled):
        url = f"{F}/{wifi['id']}/rooms/{rooms[room]['id']}"
        return pg_client.put(url, headers=h, json={"enabled": enabled}).status_code

    assert set_flag("P21", False) == 204 and set_flag("P11", True) == 204
    assert price_of(pg_client, h, wifi["id"], rooms["P21"]["id"])["applies"] is False
    assert price_of(pg_client, h, wifi["id"], rooms["P11"]["id"])["applies"] is True
    assert set_flag("P21", None) == 204  # bỏ ghi đè → theo phạm vi
    assert price_of(pg_client, h, wifi["id"], rooms["P21"]["id"])["applies"] is True


def test_sao_chep_cai_dat_phi_sang_phong_khac(pg_client, new_owner):
    h, _ = new_owner()
    rooms, _ = make_house(pg_client, h)
    rent = fee(pg_client, h, unit_price=2_000_000, effective_from="2026-01-01")
    pg_client.put(
        f"{F}/{rent['id']}/prices",
        headers=h,
        json={"unit_price": 2_700_000, "effective_from": "2026-01-01", "room_ids": [rooms["P11"]["id"]]},
    )
    pg_client.put(f"{F}/{rent['id']}/rooms/{rooms['P11']['id']}", headers=h, json={"enabled": True})
    res = pg_client.post(
        f"{F}/copy-from-room",
        headers=h,
        json={"source_room_id": rooms["P11"]["id"], "target_room_ids": [rooms["P12"]["id"], rooms["P21"]["id"]]},
    )
    assert res.json() == {"copied_rooms": 2}
    for code in ("P12", "P21"):
        assert price_of(pg_client, h, rent["id"], rooms[code]["id"])["unit_price"] == 2_700_000
    assert price_of(pg_client, h, rent["id"], rooms["P22"]["id"])["unit_price"] == 2_000_000  # không bị ảnh hưởng


def test_sua_va_ngung_dung_khoan_phi(pg_client, new_owner):
    h, _ = new_owner()
    wifi = fee(pg_client, h, name="Wifi", is_rent=False, unit_price=50_000, effective_from="2026-01-01")
    upd = pg_client.patch(f"{F}/{wifi['id']}", headers=h, json={"name": "Internet", "active": False}).json()
    assert upd["name"] == "Internet" and upd["active"] is False
    assert pg_client.get(F, headers=h).json() == []
    assert len(pg_client.get(F, headers=h, params={"include_inactive": True}).json()) == 1


def test_phan_quyen_va_cach_ly_ho(pg_client, new_owner):
    ha, _ = new_owner("A")
    hb, _ = new_owner("B")
    rooms_b, _ = make_house(pg_client, hb)
    rent_b = fee(pg_client, hb, unit_price=1_000_000, effective_from="2026-01-01")
    # hộ A không thấy, không sửa được khoản phí/giá của hộ B
    assert pg_client.get(F, headers=ha).json() == []
    assert pg_client.get(f"{F}/{rent_b['id']}/prices", headers=ha).status_code == 404
    assert (
        pg_client.put(
            f"{F}/{rent_b['id']}/prices", headers=ha, json={"unit_price": 1, "effective_from": "2026-01-01"}
        ).status_code
        == 404
    )
    assert pg_client.patch(f"{F}/{rent_b['id']}", headers=ha, json={"name": "hack"}).status_code == 404
    # hộ A đặt giá cho phòng của hộ B → 404
    rent_a = fee(pg_client, ha)
    assert (
        pg_client.put(
            f"{F}/{rent_a['id']}/prices",
            headers=ha,
            json={"unit_price": 1, "effective_from": "2026-01-01", "room_ids": [rooms_b["P11"]["id"]]},
        ).status_code
        == 404
    )
    # người nhà không có quyền sửa chỉ xem được
    created = pg_client.post(
        "/api/v1/auth/members", headers=ha, json={"username": "chi.xem", "display_name": "X"}
    ).json()
    pw = created["temporary_password"]
    t = pg_client.post("/api/v1/auth/login", json={"login": "chi.xem", "password": pw}).json()["access_token"]
    pg_client.post(
        "/api/v1/auth/change-password",
        headers=bearer(t),
        json={"current_password": pw, "new_password": "mat-khau-moi-1"},
    )
    t = pg_client.post("/api/v1/auth/login", json={"login": "chi.xem", "password": "mat-khau-moi-1"}).json()[
        "access_token"
    ]
    assert pg_client.get(F, headers=bearer(t)).status_code == 200
    assert pg_client.post(F, headers=bearer(t), json={"name": "Z", "calc_method": "fixed"}).status_code == 403
    assert (
        pg_client.put(
            f"{F}/{rent_a['id']}/prices", headers=bearer(t), json={"unit_price": 1, "effective_from": "2026-01-01"}
        ).status_code
        == 403
    )
