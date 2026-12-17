"""Công thức tính tiền THUẦN (không truy cập DB) – BA mục 5.8, BR-14, BR-15, BR-16, BR-18, BR-20, BR-21.

Mọi hàm nhận/trả int (đồng). Nhân trước, chia sau, làm tròn một lần (BR-18).
Các test nghiệm thu nằm ở tests/unit/test_billing_calculator.py.
"""

import calendar
from datetime import date, timedelta

from app.core.money import round_half_up_div


def days_stayed(move_in: date, move_out: date) -> int:
    """BR-15: số ngày ở = ngày trả phòng − ngày vào ở (tính ngày vào, không tính ngày trả)."""
    days = (move_out - move_in).days
    if days < 0:
        raise ValueError("Ngày trả phòng phải sau hoặc bằng ngày vào ở")
    return days


def month_bounds(year: int, month: int) -> tuple[date, date]:
    """BR-11: tháng tính tiền phòng và phí cố định là tháng lịch. Trả (ngày đầu, ngày cuối)."""
    return date(year, month, 1), date(year, month, calendar.monthrange(year, month)[1])


def previous_month(year: int, month: int) -> tuple[int, int]:
    return (year - 1, 12) if month == 1 else (year, month - 1)


def closing_date(year: int, month: int, closing_day: int) -> date:
    """BR-27: ngày chốt số của một tháng; ngày 29–31 gặp tháng ngắn thì chốt ngày cuối tháng."""
    if not 1 <= closing_day <= 31:
        raise ValueError("Ngày chốt phải từ 1 đến 31")
    return date(year, month, min(closing_day, calendar.monthrange(year, month)[1]))


def due_date(sent_on: date, due_days: int | None) -> date | None:
    """Hạn đóng = ngày gửi + số ngày hộ cài. Hộ chưa cài thì không có hạn."""
    return None if due_days is None else sent_on + timedelta(days=due_days)


def meter_usage(
    previous: int, reading: int, old_meter_end: int | None = None, new_meter_start: int | None = None
) -> int:
    """BR-01: số dùng của kỳ. Thay đồng hồ: phần của đồng hồ cũ cộng phần của đồng hồ mới."""
    if old_meter_end is None and new_meter_start is None:
        if reading < previous:
            raise ValueError("Chỉ số mới nhỏ hơn chỉ số cũ: phải khai báo thay đồng hồ")
        return reading - previous
    if old_meter_end is None or new_meter_start is None:
        raise ValueError("Thay đồng hồ cần cả chỉ số cuối đồng hồ cũ và chỉ số đầu đồng hồ mới")
    if old_meter_end < previous or reading < new_meter_start:
        raise ValueError("Chỉ số thay đồng hồ không hợp lệ")
    return (old_meter_end - previous) + (reading - new_meter_start)


def average_unit_price(bill_total: int, bill_kwh: int) -> int:
    """BR-14: đơn giá bình quân để hiển thị (làm tròn về đồng). Tiền từng phòng tính bằng
    electricity_by_utility_bill (nhân trước chia sau) để không lệch do làm tròn đơn giá."""
    return round_half_up_div(bill_total, bill_kwh)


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


def deposit_penalty(deposit: int, percent: int) -> int:
    """Phần cọc bị trừ khi ở đủ tháng nhưng không báo trước đủ ngày (vd 50% cọc), làm tròn xuống đồng."""
    if deposit < 0 or not 0 <= percent <= 100:
        raise ValueError("Tiền cọc không âm, tỉ lệ từ 0 đến 100")
    return deposit * percent // 100


def settle_deposit(deposit: int, final_total: int, deductions: int, refund: bool) -> tuple[int, int]:
    """Tất toán khi trả phòng (BR-06): trả về (tiền trả lại người thuê, tiền người thuê còn nợ).

    Hoàn cọc: cọc − khấu trừ (phần cọc bị trừ, phí môi giới, hư hỏng) − hóa đơn cuối kỳ.
    Mất cọc: nhà giữ cọc, hóa đơn cuối kỳ thu riêng. Luôn có ít nhất một trong hai số bằng 0.
    """
    if deposit < 0 or deductions < 0:
        raise ValueError("Tiền cọc và khấu trừ không được âm")
    kept = deposit - deductions if refund else 0
    balance = kept - final_total
    return max(balance, 0), max(-balance, 0)
