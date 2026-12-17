"""Dựng dòng hóa đơn (BA 5.8): nghiệm thu P3, tính theo ngày, đồng hồ chung, hóa đơn điện lực, xe theo loại."""

from datetime import date

from app.services import invoice_builder as b

FULL = b.Span(date(2026, 12, 3), date(2027, 1, 3))  # kỳ 12/2026 của nhà chốt ngày 3: 31 ngày
RENT = b.FeeInput(1, "Tiền phòng", "per_room", None, True, 2_800_000, 0)
ELEC = b.FeeInput(2, "Điện", "meter", "electric", False, 3_500, 1)
WATER = b.FeeInput(3, "Nước", "meter", "water", False, 20_000, 2)
WIFI = b.FeeInput(4, "Wifi", "per_room", None, True, 50_000, 3)
TRASH = b.FeeInput(5, "Rác", "per_room", None, True, 20_000, 4)
PARK = b.FeeInput(6, "Giữ xe", "per_vehicle", None, True, None, 5)
FEES = [RENT, ELEC, WATER, WIFI, TRASH, PARK]


def p3_lines():
    fixed = b.fixed_fee_lines(FEES, FULL, 31, 2, [b.VehicleInput("Xe máy", 200_000, 2)])
    meters = b.meter_fee_lines(
        FEES,
        [
            b.MeterShare(10, "Điện P3", "electric", "fixed", 92, previous_reading=1200, reading=1292),
            b.MeterShare(11, "Nước P3", "water", "fixed", 5, previous_reading=40, reading=45),
        ],
        None,
    )
    return fixed, meters


def test_nghiem_thu_p3_ra_3692000():
    fixed, meters = p3_lines()
    assert fixed.warnings == [] and meters.warnings == []
    subtotal, rounding, total = b.totals(fixed.lines + meters.lines, "none")
    assert (subtotal, rounding, total) == (3_692_000, 0, 3_692_000)
    amounts = {line.label: line.amount for line in fixed.lines + meters.lines}
    assert amounts == {
        "Tiền phòng": 2_800_000,
        "Điện": 322_000,
        "Nước": 100_000,
        "Wifi": 50_000,
        "Rác": 20_000,
        "Giữ xe – Xe máy": 400_000,
    }


def test_tinh_theo_ngay_vao_ngay_16_thang_31_ngay():
    span = b.Span(date(2027, 1, 16), date(2027, 2, 1))  # kỳ tháng 1 của hộ chốt ngày 1
    rent = b.FeeInput(1, "Tiền phòng", "per_room", None, True, 2_000_000)
    built = b.fixed_fee_lines([rent], span, 31, 1, [])
    line = built.lines[0]
    assert (line.amount, line.days, line.period_days) == (1_032_258, 16, 31)
    assert b.totals(built.lines, "none")[2] == 1_032_258
    assert b.totals(built.lines, "total") == (1_032_258, -258, 1_032_000)


def test_khoan_tat_tinh_theo_ngay_thi_tinh_tron_thang():
    span = b.Span(date(2027, 1, 16), date(2027, 2, 1))
    trash = b.FeeInput(5, "Rác", "per_room", None, False, 20_000)
    assert b.fixed_fee_lines([trash], span, 31, 1, []).lines[0].amount == 20_000


def test_xe_theo_loai():
    vehicles = [b.VehicleInput("Xe tay ga", 250_000, 1), b.VehicleInput("Xe số", 150_000, 1)]
    built = b.fixed_fee_lines([PARK], FULL, 31, 1, vehicles)
    assert [line.amount for line in built.lines] == [250_000, 150_000]


def test_theo_nguoi():
    water = b.FeeInput(7, "Nước khoán", "per_person", None, True, 100_000)
    line = b.fixed_fee_lines([water], FULL, 31, 3, []).lines[0]
    assert (line.quantity, line.amount) == (3, 300_000)


def test_chia_theo_hoa_don_dien_luc():
    elec = b.FeeInput(2, "Điện", "utility_bill_split", "electric", False, None)
    share = b.MeterShare(10, "Điện P3", "electric", "utility_bill", 92)
    built = b.meter_fee_lines([elec], [share], b.UtilityBillInput(1_000_000, 400))
    line = built.lines[0]
    assert (line.quantity, line.unit_price, line.amount) == (92, 2_500, 230_000)


def test_thieu_hoa_don_dien_luc_thi_canh_bao():
    elec = b.FeeInput(2, "Điện", "utility_bill_split", "electric", False, None)
    share = b.MeterShare(10, "Điện P3", "electric", "utility_bill", 92)
    built = b.meter_fee_lines([elec], [share], None)
    assert built.lines == [] and "hóa đơn điện lực" in built.warnings[0]


def test_dien_khong_tinh_trung_khi_dong_ho_dung_cach_kia():
    # đồng hồ chia theo hóa đơn điện lực thì khoản "Điện" đơn giá cố định bỏ qua
    share = b.MeterShare(10, "Điện P3", "electric", "utility_bill", 92)
    built = b.meter_fee_lines([ELEC], [share], b.UtilityBillInput(1_000_000, 400))
    assert built.lines == [] and built.warnings == []


def test_dong_ho_chung_chia_deu_ba_phong():
    # 100 số chia đều 3 phòng (một phòng là phòng người nhà, không tính): mỗi phòng 33,33 số
    share = b.MeterShare(12, "Nước chung", "water", "fixed", 100, weight=1, total_weight=3)
    line = b.meter_fee_lines([WATER], [share], None).lines[0]
    assert line.amount == 666_667 and line.quantity == 33 and line.meta["share"] == "1/3"


def test_chua_nhap_chi_so_hoac_chua_co_gia():
    share = b.MeterShare(10, "Điện P3", "electric", "fixed", None)
    assert "Chưa nhập chỉ số" in b.meter_fee_lines([ELEC], [share], None).warnings[0]
    no_price = b.FeeInput(1, "Tiền phòng", "per_room", None, True, None)
    assert "chưa có đơn giá" in b.fixed_fee_lines([no_price], FULL, 31, 1, []).warnings[0]
    assert "chưa gắn đồng hồ" in b.meter_fee_lines([ELEC], [], None).warnings[0]


def test_ti_phan_dong_ho_chung():
    assert b.split_weight("equal", 3, None) == 1
    assert b.split_weight("by_people", 3, None) == 3
    assert b.split_weight("by_ratio", 3, 2500) == 2500


def test_lam_tron_tung_dong_nua_len():
    lines = [
        b.Line(None, "Điện", 15, 3_500, 52_500),
        b.Line(None, "Nước", 2, 20_000, 40_000),
        b.Line(None, "x", 1, 1, 66_499),
    ]
    b.round_lines(lines)
    assert [ln.amount for ln in lines] == [53_000, 40_000, 66_000]
    assert b.totals(lines, "line") == (159_000, 0, 159_000)


def test_lam_tron_tong_nua_len():
    lines = [b.Line(None, "Điện", 71, 3_500, 248_500)]
    assert b.totals(lines, "total") == (248_500, 500, 249_000)
    assert b.totals(lines, "none") == (248_500, 0, 248_500)


def test_lam_tron_tung_dong_khong_doi_tien_coc():
    lines = [b.Line(None, "Tiền cọc", 1, 2_000_500, 2_000_500, meta={"deposit": True})]
    b.round_lines(lines)
    assert lines[0].amount == 2_000_500
