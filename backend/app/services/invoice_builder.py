"""Dựng các dòng hóa đơn từ dữ liệu đã nạp sẵn, THUẦN (không truy cập DB) – BA mục 5.3, 5.8.

Quy tắc: BR-13 (đồng hồ chung), BR-14 (chia theo hóa đơn điện lực), BR-15 (tính theo ngày),
BR-16 (xe theo loại), BR-18 (mỗi dòng làm tròn về đồng, làm tròn 1.000đ chỉ cho tổng).
Service nạp dữ liệu và lưu kết quả; mọi phép tính tiền nằm ở đây và ở billing_calculator.
"""

from dataclasses import dataclass, field
from datetime import date

from app.core.money import round_half_up_div, round_to_thousand

METER_METHODS = ("meter", "utility_bill_split")


@dataclass(frozen=True)
class Span:
    """Khoảng ngày tính tiền [start, end) – tính ngày đầu, không tính ngày cuối (BR-15)."""

    start: date
    end: date

    @property
    def days(self) -> int:
        return max((self.end - self.start).days, 0)


@dataclass(frozen=True)
class FeeInput:
    fee_template_id: int
    name: str
    calc_method: str
    meter_type: str | None
    prorate: bool
    unit_price: int | None  # None: chưa có giá hiệu lực ở kỳ này
    sort_order: int = 0
    is_rent: bool = False  # tiền phòng: khoản duy nhất thu trước (BA §5.6)


@dataclass(frozen=True)
class VehicleInput:
    type_name: str
    unit_price: int
    count: int


@dataclass(frozen=True)
class MeterShare:
    """Phần của phòng trên một đồng hồ trong kỳ.

    weight/total_weight: tỉ phần của phòng (đồng hồ riêng: 1/1). Phần của phòng người nhà, phòng trống
    vẫn nằm trong total_weight nhưng không tính tiền cho ai (BR-13).
    """

    meter_id: int
    meter_name: str
    meter_type: str
    pricing_mode: str
    usage: int | None  # số dùng cả đồng hồ trong kỳ; None = chưa nhập chỉ số
    weight: int = 1
    total_weight: int = 1
    previous_reading: int | None = None
    reading: int | None = None


@dataclass(frozen=True)
class UtilityBillInput:
    total_amount: int
    total_kwh: int


@dataclass
class Line:
    fee_template_id: int | None
    label: str
    quantity: int
    unit_price: int
    amount: int
    days: int | None = None
    period_days: int | None = None
    meta: dict | None = None
    sort_order: int = 0


@dataclass
class Built:
    lines: list[Line] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def _prorated(amount_month: int, fee: FeeInput, span: Span, period_days: int) -> tuple[int, int | None, int | None]:
    """(thành tiền, số ngày, số ngày kỳ). Khoản tắt tính theo ngày, hoặc ở đủ kỳ: tính tròn tháng."""
    if not fee.prorate or span.days >= period_days:
        return amount_month, None, None
    return round_half_up_div(amount_month * span.days, period_days), span.days, period_days


def fixed_fee_lines(
    fees: list[FeeInput], span: Span, period_days: int, people_count: int, vehicles: list[VehicleInput]
) -> Built:
    """Tiền phòng, khoản theo phòng, khoán, theo người, theo xe cho khoảng ngày `span` của một kỳ."""
    out = Built()
    if span.days <= 0:
        return out
    for fee in sorted(fees, key=lambda f: f.sort_order):
        if fee.calc_method in METER_METHODS or fee.calc_method == "one_time":
            continue
        if fee.calc_method == "per_vehicle":
            for v in vehicles:
                if v.count <= 0:
                    continue
                amount, days, pdays = _prorated(v.count * v.unit_price, fee, span, period_days)
                out.lines.append(
                    Line(
                        fee.fee_template_id,
                        f"{fee.name} – {v.type_name}",
                        v.count,
                        v.unit_price,
                        amount,
                        days,
                        pdays,
                        {"vehicle_type": v.type_name, "from": span.start.isoformat(), "to": span.end.isoformat()},
                        fee.sort_order,
                    )
                )
            continue
        if fee.unit_price is None:
            out.warnings.append(f"Khoản “{fee.name}” chưa có đơn giá cho kỳ này")
            continue
        quantity = people_count if fee.calc_method == "per_person" else 1
        amount, days, pdays = _prorated(quantity * fee.unit_price, fee, span, period_days)
        meta = {"from": span.start.isoformat(), "to": span.end.isoformat()}
        if fee.is_rent:
            meta["rent"] = True
        out.lines.append(
            Line(
                fee.fee_template_id,
                fee.name,
                quantity,
                fee.unit_price,
                amount,
                days,
                pdays,
                meta,
                fee.sort_order,
            )
        )
    return out


def meter_fee_lines(fees: list[FeeInput], shares: list[MeterShare], bill: UtilityBillInput | None) -> Built:
    """Điện nước theo chỉ số (đơn giá cố định) hoặc chia theo hóa đơn điện lực (BR-14).

    Mỗi khoản theo đồng hồ chỉ dùng đồng hồ cùng loại có cách tính giá khớp (pricing.meter_fee_state),
    nên điện không bị tính trùng. Phòng chưa gắn đồng hồ thì báo cảnh báo.
    """
    out = Built()
    for fee in sorted(fees, key=lambda f: f.sort_order):
        if fee.calc_method not in METER_METHODS:
            continue
        wanted_mode = "fixed" if fee.calc_method == "meter" else "utility_bill"
        same_type = [s for s in shares if s.meter_type == fee.meter_type]
        matching = [s for s in same_type if s.pricing_mode == wanted_mode]
        if not same_type:
            out.warnings.append(f"Phòng chưa gắn đồng hồ cho khoản “{fee.name}”")
            continue
        for s in matching:
            if s.usage is None:
                out.warnings.append(f"Chưa nhập chỉ số đồng hồ “{s.meter_name}”")
                continue
            meta = {
                "meter_id": s.meter_id,
                "meter": s.meter_name,
                "meter_type": s.meter_type,
                "previous": s.previous_reading,
                "reading": s.reading,
                "usage": s.usage,
            }
            if s.total_weight != s.weight:
                meta["share"] = f"{s.weight}/{s.total_weight}"
            room_usage_x_w = s.usage * s.weight  # số dùng của phòng = usage × weight ÷ total_weight
            quantity = round_half_up_div(room_usage_x_w, s.total_weight)
            if fee.calc_method == "meter":
                if fee.unit_price is None:
                    out.warnings.append(f"Khoản “{fee.name}” chưa có đơn giá cho kỳ này")
                    continue
                amount = round_half_up_div(room_usage_x_w * fee.unit_price, s.total_weight)
                unit = fee.unit_price
            else:
                if bill is None:
                    out.warnings.append("Chưa nhập hóa đơn điện lực của kỳ (BR-14)")
                    continue
                amount = round_half_up_div(room_usage_x_w * bill.total_amount, s.total_weight * bill.total_kwh)
                unit = round_half_up_div(bill.total_amount, bill.total_kwh)
                meta["average_unit_price"] = unit
            out.lines.append(
                Line(fee.fee_template_id, fee.name, quantity, unit, amount, meta=meta, sort_order=fee.sort_order)
            )
    return out


def round_lines(lines: list[Line]) -> None:
    """Làm tròn từng dòng đến 1.000đ, nửa lên (vd 52.500 → 53.000), khi hộ chọn làm tròn từng dòng."""
    for line in lines:
        if not (line.meta or {}).get("deposit"):  # tiền cọc giữ đúng số đã thỏa thuận
            line.amount = round_to_thousand(line.amount)


def totals(lines: list[Line], rounding: str) -> tuple[int, int, int]:
    """(tổng các dòng, phần làm tròn, tổng phải trả). "total": làm tròn tổng đến 1.000đ (BR-18);
    "line": các dòng đã làm tròn bằng round_lines nên tổng không làm tròn thêm."""
    subtotal = sum(line.amount for line in lines)
    total = round_to_thousand(subtotal) if rounding == "total" else subtotal
    return subtotal, total - subtotal, total


def split_weight(split_method: str | None, room_people: int, ratio_bp: int | None) -> int:
    """Tỉ phần của một phòng trên đồng hồ chung (BR-13)."""
    if split_method == "by_people":
        return max(room_people, 0)
    if split_method == "by_ratio":
        return ratio_bp or 0
    return 1
