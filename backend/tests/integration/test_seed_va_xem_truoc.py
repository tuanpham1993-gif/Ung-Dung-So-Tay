"""Nghiệm thu thiết lập nhà (SRS mục 7): nhà mẫu P3 = 3.692.000đ và một nhà khác hẳn, không sửa code/schema."""

from app.models import Room
from scripts.seed_nha_mau import DEMO_PASSWORD, seed_day_tro, seed_nha_mau
from tests.integration.conftest import bearer

PREVIEW = "/api/v1/setup/preview-invoice"
H = "/api/v1/households/current"


def login(c, phone):
    t = c.post("/api/v1/auth/login", json={"login": phone, "password": DEMO_PASSWORD}).json()["access_token"]
    return bearer(t)


def rooms_of(c, h):
    return {r["code"]: r for r in c.get(f"{H}/structure", headers=h).json()["rooms"]}


def lines_by_name(preview):
    return {line["name"]: line for line in preview["lines"]}


def test_nha_mau_4_lau_10_phong_8_cho_thue(pg_client, session_factory):
    with session_factory() as db:
        seed_nha_mau(db)
    h = login(pg_client, "0900000001")
    st = pg_client.get(f"{H}/structure", headers=h).json()
    assert len(st["floors"]) == 4 and len(st["rooms"]) == 10 and st["buildings"] == []
    types = {r["code"]: r["type"] for r in st["rooms"]}
    assert [c for c, t in types.items() if t == "family"] == ["P8", "P10"]
    assert sum(1 for t in types.values() if t == "rental") == 8
    assert pg_client.get(H, headers=h).json()["setup_completed"] is True


def test_hoa_don_mau_P3_ra_dung_3_692_000(pg_client, session_factory):
    with session_factory() as db:
        seed_nha_mau(db)
    h = login(pg_client, "0900000001")
    rooms = rooms_of(pg_client, h)
    vehicle = pg_client.get(f"{H}/vehicle-types", headers=h).json()[0]
    res = pg_client.post(
        PREVIEW,
        headers=h,
        json={
            "room_id": rooms["P3"]["id"],
            "period": "2026-12-01",
            "electric_units": 92,
            "water_units": 5,
            "people": 2,
            "vehicles": {str(vehicle["id"]): 2},
        },
    )
    assert res.status_code == 200, res.text
    body = res.json()
    assert body["total"] == 3_692_000 and body["incomplete"] is False
    lines = lines_by_name(body)
    assert lines["Tiền phòng"]["amount"] == 2_800_000
    assert lines["Điện"]["amount"] == 92 * 3_500
    assert lines["Nước"]["amount"] == 5 * 20_000
    assert lines["Giữ xe"]["amount"] == 400_000


def test_gia_phong_khac_nhau_va_phong_nguoi_nha_khong_co_dong_ho_rieng(pg_client, session_factory):
    with session_factory() as db:
        seed_nha_mau(db)
    h = login(pg_client, "0900000001")
    rooms = rooms_of(pg_client, h)
    p2 = pg_client.post(PREVIEW, headers=h, json={"room_id": rooms["P2"]["id"], "period": "2026-12-01"}).json()
    assert lines_by_name(p2)["Tiền phòng"]["amount"] == 1_400_000
    # P8 dùng đồng hồ chung (chia đều): khoản điện theo chỉ số vẫn thuộc cách tính cố định của đồng hồ chung
    meters = pg_client.get("/api/v1/meters", headers=h).json()
    shared = [m for m in meters if m["kind"] == "shared"]
    assert len(shared) == 2 and all(
        {r["room_id"] for r in m["rooms"]} == {rooms["P8"]["id"], rooms["P10"]["id"]} for m in shared
    )


def test_doi_gia_tu_ky_sau_xem_truoc_ky_truoc_khong_doi(pg_client, session_factory):
    with session_factory() as db:
        seed_nha_mau(db)
    h = login(pg_client, "0900000001")
    rooms = rooms_of(pg_client, h)
    elec = next(f for f in pg_client.get("/api/v1/fees", headers=h).json() if f["name"] == "Điện")
    pg_client.put(
        f"/api/v1/fees/{elec['id']}/prices", headers=h, json={"unit_price": 4_000, "effective_from": "2027-02-10"}
    )
    body = {"room_id": rooms["P3"]["id"], "electric_units": 100}
    jan = pg_client.post(PREVIEW, headers=h, json={**body, "period": "2027-01-01"}).json()
    feb = pg_client.post(PREVIEW, headers=h, json={**body, "period": "2027-02-01"}).json()
    assert lines_by_name(jan)["Điện"]["amount"] == 350_000
    assert lines_by_name(feb)["Điện"]["amount"] == 400_000


def test_nha_khac_hang_day_tro_12_phong_khong_nuoc_khong_sua_code(pg_client, session_factory):
    with session_factory() as db:
        seed_day_tro(db)
    h = login(pg_client, "0900000002")
    st = pg_client.get(f"{H}/structure", headers=h).json()
    assert st["buildings"] == [] and st["floors"] == [] and len(st["rooms"]) == 12
    meters = pg_client.get("/api/v1/meters", headers=h).json()
    assert len(meters) == 12 and all(m["meter_type"] == "electric" for m in meters)  # không có đồng hồ nước
    r1 = rooms_of(pg_client, h)["R1"]
    vehicle = pg_client.get(f"{H}/vehicle-types", headers=h).json()[0]
    body = pg_client.post(
        PREVIEW,
        headers=h,
        json={"room_id": r1["id"], "period": "2026-12-01", "people": 3, "vehicles": {str(vehicle["id"]): 1}},
    ).json()
    lines = lines_by_name(body)
    assert lines["Nước"]["amount"] == 300_000 and lines["Nước"]["quantity"] == 3  # 100.000đ/người
    assert lines["Điện"]["amount"] is None and "hóa đơn điện lực" in lines["Điện"]["note"]
    assert body["incomplete"] is True  # còn chờ hóa đơn điện lực
    # 1.500.000 + 300.000 + 30.000 + 100.000 = 1.930.000, hộ bật làm tròn 1.000đ
    assert body["subtotal"] == 1_930_000 and body["total"] == 1_930_000 and body["rounded"] is True


def test_hai_nha_cach_ly_nhau(pg_client, session_factory):
    with session_factory() as db:
        seed_nha_mau(db)
        seed_day_tro(db)
    a, b = login(pg_client, "0900000001"), login(pg_client, "0900000002")
    assert len(rooms_of(pg_client, a)) == 10 and len(rooms_of(pg_client, b)) == 12
    room_b = next(iter(rooms_of(pg_client, b).values()))
    # xem trước phòng của nhà kia → 404
    assert pg_client.post(PREVIEW, headers=a, json={"room_id": room_b["id"]}).status_code == 404
    with session_factory() as db:
        assert db.query(Room).count() == 22


def test_dong_ho_dung_cach_tinh_gia_khong_tinh_dien_hai_lan(pg_client, new_owner):
    """Hộ có cả khoản điện theo chỉ số và theo hóa đơn điện lực: mỗi phòng chỉ tính theo cách đồng hồ của nó."""
    h, _ = new_owner()
    body = {"buildings": [{"name": None, "floors": [{"name": None, "rooms": [{"code": "A"}, {"code": "B"}]}]}]}
    rooms = {r["code"]: r["id"] for r in pg_client.post(f"{H}/structure/bulk", headers=h, json=body).json()["rooms"]}
    pg_client.post(
        "/api/v1/fees",
        headers=h,
        json={"name": "Điện cố định", "calc_method": "meter", "meter_type": "electric", "unit_price": 3_500},
    )
    pg_client.post(
        "/api/v1/fees",
        headers=h,
        json={"name": "Điện hóa đơn", "calc_method": "utility_bill_split", "meter_type": "electric"},
    )
    pg_client.post(
        "/api/v1/meters",
        headers=h,
        json={"name": "A", "meter_type": "electric", "pricing_mode": "fixed", "rooms": [{"room_id": rooms["A"]}]},
    )
    pg_client.post(
        "/api/v1/meters",
        headers=h,
        json={
            "name": "B",
            "meter_type": "electric",
            "pricing_mode": "utility_bill",
            "rooms": [{"room_id": rooms["B"]}],
        },
    )
    a = lines_by_name(pg_client.post(PREVIEW, headers=h, json={"room_id": rooms["A"], "electric_units": 10}).json())
    b = lines_by_name(pg_client.post(PREVIEW, headers=h, json={"room_id": rooms["B"]}).json())
    assert list(a) == ["Điện cố định"] and a["Điện cố định"]["amount"] == 35_000
    assert list(b) == ["Điện hóa đơn"] and b["Điện hóa đơn"]["amount"] is None


def test_mau_co_san_khong_chua_don_gia(pg_client, new_owner):
    h, _ = new_owner()
    presets = pg_client.get("/api/v1/setup/presets", headers=h).json()
    assert {k for f in presets["fees"] for k in f} == {
        "name",
        "calc_method",
        "meter_type",
        "is_rent",
        "prorate",
        "hint",
    }
    assert all(isinstance(v, str) for v in presets["vehicle_types"])  # chỉ có tên, không có giá
    assert {t["key"] for t in presets["house_types"]} >= {"multi_floor", "single_row"}
