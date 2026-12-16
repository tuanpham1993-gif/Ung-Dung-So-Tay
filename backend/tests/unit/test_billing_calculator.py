"""Tiêu chí nghiệm thu về tiền (SRS mục 7)."""

from datetime import date

import pytest

from app.services import billing_calculator as calc


def test_hoa_don_P3():
    tien = 2_800_000 + 92 * 3_500 + 5 * 20_000 + 50_000 + 20_000 + calc.vehicle_fee({"xe_may": 2}, {"xe_may": 200_000})
    assert tien == 3_692_000


def test_tinh_theo_ngay_vao_giua_thang():
    assert calc.prorate(2_000_000, 16, 31) == 1_032_258


def test_so_ngay_o():
    assert calc.days_stayed(date(2026, 1, 10), date(2026, 1, 25)) == 15


def test_chia_theo_hoa_don_dien_luc():
    assert calc.electricity_by_utility_bill(92, 1_000_000, 400) == 230_000


def test_chenh_lech_dien():
    assert calc.electricity_difference(1_000_000, 900_000) == 100_000


def test_xe_theo_loai():
    prices = {"tay_ga": 250_000, "xe_so": 150_000}
    assert calc.vehicle_fee({"tay_ga": 1, "xe_so": 1}, prices) == 400_000


def test_hoan_coc_du_dieu_kien():
    assert (
        calc.deposit_refund(2_800_000, 422_000, 0, notice_days=30, months_stayed=8, min_notice_days=30, min_months=6)
        == 2_378_000
    )


def test_khong_hoan_coc_bao_truoc_thieu():
    assert (
        calc.deposit_refund(2_800_000, 422_000, 0, notice_days=10, months_stayed=8, min_notice_days=30, min_months=6)
        is None
    )


def test_khong_hoan_coc_o_chua_du_6_thang():
    assert (
        calc.deposit_refund(2_800_000, 422_000, 0, notice_days=30, months_stayed=4, min_notice_days=30, min_months=6)
        is None
    )


def test_xe_chua_co_gia_bi_tu_choi():
    import pytest

    with pytest.raises(ValueError):
        calc.vehicle_fee({"xe_dap": 1}, {"tay_ga": 250_000})


def test_du_di_hoan_coc_khong_phai_viec_cua_ham_de_xuat():
    # Ở 8 tháng, báo trước 15 ngày: đề xuất không hoàn (chủ nhà du di ở service, BR-22)
    assert (
        calc.deposit_refund(2_800_000, 0, 0, notice_days=15, months_stayed=8, min_notice_days=30, min_months=6) is None
    )


def test_hoan_coc_am_la_con_no():
    assert calc.deposit_refund(1_000_000, 1_500_000, 0, 30, 8, 30, 6) == -500_000


def test_ky_chay_tu_ngay_chot_den_truoc_ngay_chot_thang_sau():
    assert calc.period_bounds(2026, 12, 3) == (date(2026, 12, 3), date(2027, 1, 2))
    assert calc.period_bounds(2026, 12, 1) == (date(2026, 12, 1), date(2026, 12, 31))
    # chốt ngày 31: tháng 1 kỳ là 31/1 → 27/2 (năm thường, tháng 2 chốt ngày 28)
    assert calc.period_bounds(2027, 1, 31) == (date(2027, 1, 31), date(2027, 2, 27))
    assert calc.period_bounds(2027, 2, 31) == (date(2027, 2, 28), date(2027, 3, 30))


def test_ky_nha_anh_tuan_nguoi_vao_ngay_20_12_o_14_ngay():
    start, end = calc.period_bounds(2026, 12, 3)
    period_days = (end - start).days + 1
    assert period_days == 31
    assert calc.days_stayed(date(2026, 12, 20), date(2027, 1, 3)) == 14  # đến ngày chốt kỳ sau
    assert calc.prorate(2_800_000, 14, period_days) == 1_264_516


def test_so_dung_cua_dong_ho():
    assert calc.meter_usage(1200, 1292) == 92
    assert calc.meter_usage(1200, 1200) == 0


def test_thay_dong_ho_cong_ca_hai_phan():
    # đồng hồ cũ chạy từ 9990 đến 9999 rồi thay, đồng hồ mới từ 0 lên 85
    assert calc.meter_usage(9990, 85, old_meter_end=9999, new_meter_start=0) == 94


def test_chi_so_nho_hon_ma_khong_khai_thay_dong_ho_bi_tu_choi():
    import pytest

    with pytest.raises(ValueError):
        calc.meter_usage(1200, 1100)
    with pytest.raises(ValueError):
        calc.meter_usage(1200, 50, old_meter_end=1250)


def test_don_gia_binh_quan():
    assert calc.average_unit_price(1_000_000, 400) == 2_500
    assert calc.electricity_by_utility_bill(92, 1_000_000, 400) == 230_000


def test_so_thang_o_tinh_theo_thang_lich_tron():
    assert calc.months_stayed(date(2026, 1, 10), date(2026, 7, 10)) == 6
    assert calc.months_stayed(date(2026, 1, 10), date(2026, 7, 9)) == 5
    assert calc.months_stayed(date(2026, 1, 10), date(2026, 1, 25)) == 0
    assert calc.months_stayed(date(2026, 5, 1), date(2027, 1, 1)) == 8  # qua năm


def test_so_thang_o_vao_ngay_cuoi_thang():
    # 31/1 + 1 tháng = 28/2 (năm thường), 29/2 (năm nhuận)
    assert calc.months_stayed(date(2027, 1, 31), date(2027, 2, 28)) == 1
    assert calc.months_stayed(date(2028, 1, 31), date(2028, 2, 28)) == 0
    assert calc.months_stayed(date(2028, 1, 31), date(2028, 2, 29)) == 1
    assert calc.months_stayed(date(2026, 8, 31), date(2027, 2, 28)) == 6


def test_so_ngay_bao_truoc():
    assert calc.notice_days(date(2026, 6, 1), date(2026, 7, 1)) == 30
    assert calc.notice_days(date(2026, 7, 1), date(2026, 7, 1)) == 0


def test_ngay_sai_thu_tu_bi_tu_choi():
    import pytest

    with pytest.raises(ValueError):
        calc.months_stayed(date(2026, 7, 1), date(2026, 6, 30))
    with pytest.raises(ValueError):
        calc.notice_days(date(2026, 7, 2), date(2026, 7, 1))


# --- tất toán khi trả phòng (BR-06) ---
@pytest.mark.parametrize(
    ("deposit", "final_total", "damage", "refund", "expected"),
    [
        (2_800_000, 422_000, 0, True, (2_378_000, 0)),  # nghiệm thu SRS mục 7: cọc trừ nợ cuối kỳ
        (2_800_000, -1_961_290, 300_000, True, (4_461_290, 0)),  # thu trước dư: trả lại cả phần chưa ở
        (2_800_000, 500_000, 3_000_000, True, (0, 700_000)),  # khấu trừ vượt cọc: còn nợ
        (2_800_000, 2_800_000, 0, True, (0, 0)),  # vừa đủ
        (2_800_000, 500_000, 0, False, (0, 500_000)),  # không hoàn: giữ cọc, thu hóa đơn
        (2_800_000, -1_000_000, 0, False, (1_000_000, 0)),  # không hoàn nhưng thu trước dư vẫn trả lại
        (0, 0, 0, True, (0, 0)),
    ],
)
def test_settle_deposit(deposit, final_total, damage, refund, expected):
    assert calc.settle_deposit(deposit, final_total, damage, refund) == expected


def test_settle_deposit_tu_choi_so_am():
    with pytest.raises(ValueError):
        calc.settle_deposit(-1, 0, 0, True)
    with pytest.raises(ValueError):
        calc.settle_deposit(0, 0, -1, True)


def test_deposit_penalty_nua_coc():
    assert calc.deposit_penalty(3_000_000, 50) == 1_500_000
    assert calc.deposit_penalty(2_800_001, 50) == 1_400_000  # làm tròn xuống đồng
    assert calc.deposit_penalty(3_000_000, 0) == 0 and calc.deposit_penalty(3_000_000, 100) == 3_000_000
    with pytest.raises(ValueError):
        calc.deposit_penalty(3_000_000, 101)
