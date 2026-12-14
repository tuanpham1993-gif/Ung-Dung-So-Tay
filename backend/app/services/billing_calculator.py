"""Công thức tính tiền THUẦN (không truy cập DB) – BA mục 5.8, BR-14, BR-15, BR-16, BR-18, BR-20, BR-21.

Phụ trách: Tuấn – skill sotay-room-billing. Mọi hàm nhận/trả int (đồng).
Các test nghiệm thu nằm ở tests/unit/test_billing_calculator.py; bỏ dấu skip khi cài đặt xong từng hàm.
"""
from datetime import date


def days_stayed(move_in: date, move_out: date) -> int:
    """BR-15: số ngày ở = ngày trả phòng − ngày vào ở (tính ngày vào, không tính ngày trả)."""
    raise NotImplementedError


def prorate(monthly_amount: int, days: int, days_in_period: int) -> int:
    """BR-15: đơn giá tháng × số ngày ở ÷ số ngày của kỳ, làm tròn về đồng."""
    raise NotImplementedError


def electricity_by_utility_bill(room_kwh: int, bill_total: int, bill_kwh: int) -> int:
    """BR-14: số điện của phòng × tổng tiền ÷ tổng số điện."""
    raise NotImplementedError


def electricity_difference(bill_total: int, collected_from_rooms: int) -> int:
    """BR-21: chênh lệch = tiền hóa đơn điện lực − tổng tiền điện thu của các phòng."""
    raise NotImplementedError


def vehicle_fee(vehicles: dict[str, int], prices: dict[str, int]) -> int:
    """BR-16: Σ (số xe từng loại × giá loại xe)."""
    raise NotImplementedError


def deposit_refund(deposit: int, debt: int, damages: int, notice_days: int, months_stayed: int,
                   min_notice_days: int, min_months: int) -> int | None:
    """BR-06, BR-20: trả số tiền hoàn (có thể âm = còn nợ), hoặc None nếu không đủ điều kiện hoàn cọc.

    Đây là ĐỀ XUẤT; chủ nhà xác nhận hoặc du di (BR-22) ở service.
    """
    raise NotImplementedError
