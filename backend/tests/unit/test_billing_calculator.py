"""Tiêu chí nghiệm thu về tiền (SRS mục 7)."""
from datetime import date

from app.services import billing_calculator as calc


def test_hoa_don_P3():
    tien = (2_800_000 + 92 * 3_500 + 5 * 20_000 + 50_000 + 20_000
            + calc.vehicle_fee({"xe_may": 2}, {"xe_may": 200_000}))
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
    assert calc.deposit_refund(2_800_000, 422_000, 0, notice_days=30, months_stayed=8,
                               min_notice_days=30, min_months=6) == 2_378_000


def test_khong_hoan_coc_bao_truoc_thieu():
    assert calc.deposit_refund(2_800_000, 422_000, 0, notice_days=10, months_stayed=8,
                               min_notice_days=30, min_months=6) is None


def test_khong_hoan_coc_o_chua_du_6_thang():
    assert calc.deposit_refund(2_800_000, 422_000, 0, notice_days=30, months_stayed=4,
                               min_notice_days=30, min_months=6) is None


def test_xe_chua_co_gia_bi_tu_choi():
    import pytest

    with pytest.raises(ValueError):
        calc.vehicle_fee({"xe_dap": 1}, {"tay_ga": 250_000})


def test_du_di_hoan_coc_khong_phai_viec_cua_ham_de_xuat():
    # Ở 8 tháng, báo trước 15 ngày: đề xuất không hoàn (chủ nhà du di ở service, BR-22)
    assert calc.deposit_refund(2_800_000, 0, 0, notice_days=15, months_stayed=8,
                               min_notice_days=30, min_months=6) is None


def test_hoan_coc_am_la_con_no():
    assert calc.deposit_refund(1_000_000, 1_500_000, 0, 30, 8, 30, 6) == -500_000
