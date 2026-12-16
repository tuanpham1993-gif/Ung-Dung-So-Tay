"""Đồng hồ trên Postgres thật: riêng, chung (chia đều/theo người/tỉ lệ), không đồng hồ (FR-SET-05, BR-13)."""

H = "/api/v1/households/current"
M = "/api/v1/meters"


def make_rooms(c, h, n=4):
    body = {
        "buildings": [{"name": None, "floors": [{"name": None, "rooms": [{"code": f"P{i}"} for i in range(1, n + 1)]}]}]
    }
    return {r["code"]: r["id"] for r in c.post(f"{H}/structure/bulk", headers=h, json=body).json()["rooms"]}


def test_dong_ho_rieng_gan_mot_phong(pg_client, new_owner):
    h, _ = new_owner()
    r = make_rooms(pg_client, h)
    res = pg_client.post(
        M,
        headers=h,
        json={"name": "Điện P1", "meter_type": "electric", "initial_reading": 120, "rooms": [{"room_id": r["P1"]}]},
    )
    assert res.status_code == 201, res.text
    body = res.json()
    assert (
        body["kind"] == "private"
        and body["split_method"] is None
        and body["rooms"] == [{"room_id": r["P1"], "ratio_bp": None}]
    )
    two = pg_client.post(
        M,
        headers=h,
        json={"name": "Điện P2", "meter_type": "electric", "rooms": [{"room_id": r["P2"]}, {"room_id": r["P3"]}]},
    )
    assert two.status_code == 400  # đồng hồ riêng chỉ một phòng


def test_dong_ho_chung_chia_deu_nhu_nha_mau_p8_p10(pg_client, new_owner):
    h, _ = new_owner()
    r = make_rooms(pg_client, h)
    res = pg_client.post(
        M,
        headers=h,
        json={
            "name": "Điện chung",
            "meter_type": "electric",
            "kind": "shared",
            "split_method": "equal",
            "rooms": [{"room_id": r["P3"]}, {"room_id": r["P4"]}],
        },
    )
    assert res.status_code == 201 and len(res.json()["rooms"]) == 2


def test_chia_theo_ti_le_phai_du_100_phan_tram(pg_client, new_owner):
    h, _ = new_owner()
    r = make_rooms(pg_client, h)
    base = {"name": "Nước chung", "meter_type": "water", "kind": "shared", "split_method": "by_ratio"}
    bad = pg_client.post(
        M,
        headers=h,
        json={**base, "rooms": [{"room_id": r["P1"], "ratio_bp": 6000}, {"room_id": r["P2"], "ratio_bp": 3000}]},
    )
    assert bad.status_code == 400
    missing = pg_client.post(M, headers=h, json={**base, "name": "N2", "rooms": [{"room_id": r["P1"]}]})
    assert missing.status_code == 400
    ok = pg_client.post(
        M,
        headers=h,
        json={
            **base,
            "name": "N3",
            "rooms": [{"room_id": r["P1"], "ratio_bp": 7000}, {"room_id": r["P2"], "ratio_bp": 3000}],
        },
    )
    assert ok.status_code == 201
    # ratio khi không chia theo tỉ lệ → từ chối
    eq = pg_client.post(
        M,
        headers=h,
        json={
            "name": "Đều",
            "meter_type": "water",
            "kind": "shared",
            "split_method": "equal",
            "rooms": [{"room_id": r["P3"], "ratio_bp": 5000}],
        },
    )
    assert eq.status_code == 400


def test_rang_buoc_kieu_dong_ho(pg_client, new_owner):
    h, _ = new_owner()
    post = lambda **kw: pg_client.post(M, headers=h, json={"name": "x", "meter_type": "electric", **kw}).status_code  # noqa: E731
    assert post(kind="shared") == 422  # chung phải có cách chia
    assert post(kind="private", split_method="equal") == 422
    assert post(meter_type="water", pricing_mode="utility_bill") == 422  # hóa đơn điện lực chỉ cho điện
    assert post(initial_reading=-1) == 422


def test_mot_phong_khong_co_hai_dong_ho_cung_loai(pg_client, new_owner):
    h, _ = new_owner()
    r = make_rooms(pg_client, h)
    pg_client.post(M, headers=h, json={"name": "Điện P1", "meter_type": "electric", "rooms": [{"room_id": r["P1"]}]})
    dup = pg_client.post(
        M, headers=h, json={"name": "Điện P1 bis", "meter_type": "electric", "rooms": [{"room_id": r["P1"]}]}
    )
    assert dup.status_code == 409
    water = pg_client.post(
        M, headers=h, json={"name": "Nước P1", "meter_type": "water", "rooms": [{"room_id": r["P1"]}]}
    )
    assert water.status_code == 201  # khác loại thì được


def test_doi_dong_ho_thay_phong_va_ngung_dung(pg_client, new_owner):
    h, _ = new_owner()
    r = make_rooms(pg_client, h)
    m = pg_client.post(
        M, headers=h, json={"name": "Điện P1", "meter_type": "electric", "rooms": [{"room_id": r["P1"]}]}
    ).json()
    moved = pg_client.put(f"{M}/{m['id']}/rooms", headers=h, json=[{"room_id": r["P2"]}]).json()
    assert [x["room_id"] for x in moved["rooms"]] == [r["P2"]]
    upd = pg_client.patch(f"{M}/{m['id']}", headers=h, json={"pricing_mode": "utility_bill", "active": False}).json()
    assert upd["pricing_mode"] == "utility_bill" and upd["active"] is False
    # đồng hồ ngưng dùng không chiếm phòng
    assert (
        pg_client.post(
            M, headers=h, json={"name": "Điện mới", "meter_type": "electric", "rooms": [{"room_id": r["P2"]}]}
        ).status_code
        == 201
    )


def test_khong_dong_ho_nuoc_nha_thu_hai(pg_client, new_owner):
    """Dãy trọ một tầng: điện riêng từng phòng, không khai báo đồng hồ nước (nước tính theo người)."""
    h, _ = new_owner()
    r = make_rooms(pg_client, h, 3)
    for code, rid in r.items():
        pg_client.post(
            M, headers=h, json={"name": f"Điện {code}", "meter_type": "electric", "rooms": [{"room_id": rid}]}
        )
    meters = pg_client.get(M, headers=h).json()
    assert len(meters) == 3 and all(m["meter_type"] == "electric" for m in meters)


def test_cach_ly_ho_va_phan_quyen(pg_client, new_owner):
    ha, _ = new_owner("A")
    hb, _ = new_owner("B")
    rb = make_rooms(pg_client, hb)
    mb = pg_client.post(
        M, headers=hb, json={"name": "Điện B", "meter_type": "electric", "rooms": [{"room_id": rb["P1"]}]}
    ).json()
    assert pg_client.get(M, headers=ha).json() == []
    assert pg_client.get(f"{M}/{mb['id']}", headers=ha).status_code == 404
    assert pg_client.patch(f"{M}/{mb['id']}", headers=ha, json={"name": "hack"}).status_code == 404
    assert pg_client.put(f"{M}/{mb['id']}/rooms", headers=ha, json=[]).status_code == 404
    # hộ A gắn phòng của hộ B vào đồng hồ của mình → 404
    ma = pg_client.post(M, headers=ha, json={"name": "Điện A", "meter_type": "electric"}).json()
    assert pg_client.put(f"{M}/{ma['id']}/rooms", headers=ha, json=[{"room_id": rb["P2"]}]).status_code == 404
