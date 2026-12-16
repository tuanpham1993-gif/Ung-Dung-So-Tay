"""Công thức tính tiền THUẦN (không truy cập DB) – BA mục 5.8, BR-14, BR-15, BR-16, BR-18, BR-20, BR-21.

Mọi hàm nhận/trả int (đồng). Nhân trước, chia sau, làm tròn một lần (BR-18).
Các test nghiệm thu nằm ở tests/unit/test_billing_calculator.py.
"""

import calendar
from datetime import date

from app.core.money import round_half_up_div


def days_stayed(move_in: date, move_out: date) -> int:
    """BR-15: số ngày ở = ngày trả phòng − ngày vào ở (tính ngày vào, không tính ngày trả)."""
    days = (move_out - move_in).days
    if days < 0:
        raise ValueError("Ngày trả phòng phải sau hoặc bằng ngày vào ở")
    return days


def add_months(start: date, months: int) -> date:
    """Cộng tháng lịch; ngày không có ở tháng đích thì lấy ngày cuối tháng (31/1 + 1 tháng = 28 hoặc 29/2)."""
    index = start.month - 1 + months
    year, month = start.year + index // 12, index % 12 + 1
    return date(year, month, min(start.day, calendar.monthrange(year, month)[1]))


def months_stayed(move_in: date, move_out: date) -> int:
    """BR-20: số tháng ở tròn theo lịch, tính từ ngày vào ở đến ngày trả phòng.

    Vào 10/1 thì đủ 6 tháng khi trả từ 10/7; trả 9/7 mới được 5 tháng.
    """
    if move_out < move_in:
        raise ValueError("Ngày trả phòng phải sau hoặc bằng ngày vào ở")
    months = (move_out.year - move_in.year) * 12 + move_out.month - move_in.month
    if add_months(move_in, months) > move_out:
        months -= 1
    return months


def notice_days(notice_date: date, move_out: date) -> int:
    """BR-20: số ngày báo trước = ngày trả phòng − ngày báo."""
    if move_out < notice_date:
        raise ValueError("Ngày trả phòng phải sau hoặc bằng ngày báo trả phòng")
    return (move_out - notice_date).days


def prorate(monthly_amount: int, days: int, days_in_period: int) -> int:
    """BR-15: đơn giá tháng × số ngày ở ÷ số ngày của kỳ, làm tròn về đồng."""
    return round_half_up_div(monthly_amount * days, days_in_period)


def electricity_by_utility_bill(room_kwh: int, bill_total: int, bill_kwh: int) -> int:
    """BR-14: số điện của phòng × tổng tiền ÷ tổng số điện."""
    return round_half_up_div(room_kwh * bill_total, bill_kwh)


def electricity_difference(bill_total: int, collected_from_rooms: int) -> int:
    """BR-21: chênh lệch = tiền hóa đơn điện lực − tổng tiền điện thu của các phòng."""
    return bill_total - collected_from_rooms


def vehicle_fee(vehicles: dict[str, int], prices: dict[str, int]) -> int:
    """BR-16: Σ (số xe từng loại × giá loại xe)."""
    missing = set(vehicles) - set(prices)
    if missing:
        raise ValueError(f"Loại xe chưa có giá: {sorted(missing)}")
    return sum(count * prices[kind] for kind, count in vehicles.items())


def deposit_refund(
    deposit: int, debt: int, damages: int, notice_days: int, months_stayed: int, min_notice_days: int, min_months: int
) -> int | None:
    """BR-06, BR-20: trả số tiền hoàn (có thể âm = còn nợ), hoặc None nếu không đủ điều kiện hoàn cọc.

    Đây là ĐỀ XUẤT; chủ nhà xác nhận hoặc du di (BR-22) ở service.
    """
    if notice_days < min_notice_days or months_stayed < min_months:
        return None
    return deposit - debt - damages
