"""BR-02 (giá 3 cấp), BR-17 (đổi giá từ kỳ chọn)."""

from datetime import date

from app.services.pricing import FeeScope, PriceRow, RoomRef, fee_applies, meter_fee_state, resolve_unit_price

P = date(2026, 12, 1)
ROOM = RoomRef(id=5, building_id=1, floor_id=10)


def test_chua_co_gia():
    assert resolve_unit_price([], ROOM, P) is None


def test_gia_chung_cua_ho():
    assert resolve_unit_price([PriceRow(100, date(2026, 1, 1))], ROOM, P) == 100


def test_cap_hep_hon_ghi_de_cap_rong():
    rows = [
        PriceRow(100, date(2026, 1, 1)),
        PriceRow(200, date(2026, 1, 1), building_id=1),
        PriceRow(300, date(2026, 1, 1), floor_id=10),
        PriceRow(400, date(2026, 1, 1), room_id=5),
    ]
    assert resolve_unit_price(rows, ROOM, P) == 400
    assert resolve_unit_price(rows, RoomRef(6, 1, 10), P) == 300  # phòng khác cùng lầu
    assert resolve_unit_price(rows, RoomRef(7, 1, 11), P) == 200  # cùng dãy, lầu khác
    assert resolve_unit_price(rows, RoomRef(8, 2, 20), P) == 100  # dãy khác


def test_doi_gia_tu_ky_sau_ky_truoc_khong_doi():
    rows = [PriceRow(3_500, date(2026, 1, 1)), PriceRow(4_000, date(2027, 1, 1))]
    assert resolve_unit_price(rows, ROOM, date(2026, 12, 1)) == 3_500
    assert resolve_unit_price(rows, ROOM, date(2027, 1, 1)) == 4_000
    assert resolve_unit_price(rows, ROOM, date(2027, 1, 20)) == 4_000  # ngày bất kỳ trong kỳ


def test_gia_chua_hieu_luc_thi_bo_qua():
    assert resolve_unit_price([PriceRow(100, date(2027, 1, 1))], ROOM, P) is None


def test_gia_phong_chua_hieu_luc_thi_dung_cap_rong():
    rows = [PriceRow(100, date(2026, 1, 1)), PriceRow(999, date(2027, 1, 1), room_id=5)]
    assert resolve_unit_price(rows, ROOM, P) == 100


def test_pham_vi_khoan_phi():
    assert fee_applies(FeeScope("household"), ROOM, None)
    assert fee_applies(FeeScope("floor", floor_id=10), ROOM, None)
    assert not fee_applies(FeeScope("floor", floor_id=11), ROOM, None)
    assert fee_applies(FeeScope("building", building_id=1), ROOM, None)
    assert not fee_applies(FeeScope("building", building_id=2), ROOM, None)


def test_bat_tat_rieng_cua_phong_thang_pham_vi():
    assert not fee_applies(FeeScope("household"), ROOM, False)
    assert fee_applies(FeeScope("floor", floor_id=11), ROOM, True)


def test_khoan_dien_theo_cach_tinh_gia_cua_dong_ho_khong_tinh_trung():
    assert meter_fee_state("meter", "fixed") == "use"
    assert meter_fee_state("utility_bill_split", "fixed") == "skip"
    assert meter_fee_state("utility_bill_split", "utility_bill") == "use"
    assert meter_fee_state("meter", "utility_bill") == "skip"
    assert meter_fee_state("meter", None) == "no_meter"
