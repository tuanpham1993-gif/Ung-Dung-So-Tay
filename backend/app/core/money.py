"""Tiện ích tiền: mọi số tiền là int (đồng). Không dùng float (NFR-08, BR-18)."""


def round_half_up_div(numerator: int, denominator: int) -> int:
    """Chia số nguyên, làm tròn nửa lên. Dùng cho mọi phép chia tiền."""
    if denominator <= 0:
        raise ValueError("denominator phải > 0")
    q, r = divmod(numerator, denominator)
    return q + 1 if r * 2 >= denominator else q


def round_to_thousand(amount: int) -> int:
    """Làm tròn tổng hóa đơn đến 1.000đ (chỉ áp cho tổng, khi hộ bật)."""
    return round_half_up_div(amount, 1000) * 1000


def format_vnd(amount: int) -> str:
    return f"{amount:,}".replace(",", ".") + "đ"
