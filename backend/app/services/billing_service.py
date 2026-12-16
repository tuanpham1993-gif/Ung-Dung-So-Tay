"""Kỳ, chỉ số, hóa đơn điện lực, tạo và gửi hóa đơn.

Yêu cầu: FR-ROOM-01, 03, 04, 11, BR-01, BR-03, BR-04, BR-08, BR-14, BR-15, BR-21. Phụ trách: Tuấn.
Phần này (F07 PR 1): kỳ theo ngày chốt của hộ, nhập chỉ số (BR-01), hóa đơn điện lực (BR-14).
Tạo, xem trước, gửi hóa đơn làm ở PR 2.
"""

from datetime import date

from app.core.errors import AppError, not_found
from app.models import BillingPeriod, Meter, MeterReading, UtilityBill
from app.repositories.billing_repository import BillingRepository
from app.schemas.billing import MeterReadingIn, MeterReadingRow, PeriodOut, UtilityBillIn, UtilityBillOut
from app.services import billing_calculator as calc


class BillingService:
    def __init__(self, repo: BillingRepository):
        self.repo = repo

    # --- kỳ (BR-11) ---
    def get_or_create_period(self, hid: int, year: int, month: int) -> BillingPeriod:
        if not (2000 <= year <= 2100 and 1 <= month <= 12):
            raise AppError(422, "Kỳ không hợp lệ")
        period = self.repo.get_period(hid, year, month)
        if period is not None:
            return period
        house = self.repo.get_household(hid)
        if house is None or house.closing_day is None:
            raise AppError(409, "Hộ chưa cài ngày chốt số, hãy cài trong phần chu kỳ thu tiền")
        start, end = calc.period_bounds(year, month, house.closing_day)
        return self.repo.add_period(hid, year=year, month=month, start_date=start, end_date=end)

    def period(self, hid: int, year: int, month: int) -> PeriodOut:
        period = self.get_or_create_period(hid, year, month)
        self.repo.commit()
        return PeriodOut.model_validate(period)

    def _require_editable(self, hid: int, period: BillingPeriod) -> None:
        if period.status != "open":
            raise AppError(409, "Kỳ này đã khóa, không sửa được")
        if self.repo.period_has_sent_invoice(hid, period.id):
            raise AppError(409, "Kỳ này đã gửi hóa đơn; muốn sửa hãy lập bản điều chỉnh (BR-03)")

    # --- chỉ số (FR-ROOM-03, BR-01) ---
    def _previous_reading(self, hid: int, meter: Meter, period: BillingPeriod) -> int:
        last = self.repo.last_reading_before(hid, meter.id, period)
        return last.reading if last is not None else meter.initial_reading

    @staticmethod
    def _row(meter: Meter, previous: int, r: MeterReading | None) -> MeterReadingRow:
        usage = None
        if r is not None:
            usage = calc.meter_usage(r.previous_reading, r.reading, r.old_meter_end, r.new_meter_start)
        return MeterReadingRow(
            meter_id=meter.id,
            meter_name=meter.name,
            meter_type=meter.meter_type,
            kind=meter.kind,
            pricing_mode=meter.pricing_mode,
            previous_reading=r.previous_reading if r is not None else previous,
            reading=r.reading if r else None,
            read_on=r.read_on if r else None,
            replacement_reason=r.replacement_reason if r else None,
            old_meter_end=r.old_meter_end if r else None,
            new_meter_start=r.new_meter_start if r else None,
            usage=usage,
        )

    def list_readings(self, hid: int, year: int, month: int) -> list[MeterReadingRow]:
        period = self.get_or_create_period(hid, year, month)
        by_meter = {r.meter_id: r for r in self.repo.readings_of_period(hid, period.id)}
        rows = [
            self._row(m, self._previous_reading(hid, m, period), by_meter.get(m.id))
            for m in self.repo.list_active_meters(hid)
        ]
        self.repo.commit()
        return rows

    def save_reading(
        self, hid: int, user_id: int, year: int, month: int, meter_id: int, data: MeterReadingIn, today: date
    ) -> MeterReadingRow:
        period = self.get_or_create_period(hid, year, month)
        meter = self.repo.get_meter(hid, meter_id)
        if meter is None or not meter.active:
            raise not_found("Không tìm thấy đồng hồ")
        self._require_editable(hid, period)
        if self.repo.has_reading_after(hid, meter.id, period):
            raise AppError(409, "Kỳ sau đã có chỉ số của đồng hồ này; sửa kỳ sau trước")
        if data.read_on < period.start_date or data.read_on > today:
            raise AppError(422, "Ngày ghi chỉ số phải trong kỳ hoặc sau kỳ, và không sau hôm nay")

        previous = self._previous_reading(hid, meter, period)
        reason = (data.replacement_reason or "").strip() or None
        replaced = reason is not None or data.old_meter_end is not None or data.new_meter_start is not None
        if replaced and (reason is None or data.old_meter_end is None or data.new_meter_start is None):
            raise AppError(422, "Thay đồng hồ cần đủ: lý do, chỉ số cuối đồng hồ cũ và chỉ số đầu đồng hồ mới")
        if not replaced and data.reading < previous:
            raise AppError(
                422,
                f"Chỉ số mới ({data.reading}) nhỏ hơn chỉ số cũ ({previous}). "
                "Nếu đã thay đồng hồ, hãy nhập lý do, chỉ số cuối đồng hồ cũ và chỉ số đầu đồng hồ mới",
            )
        try:
            calc.meter_usage(previous, data.reading, data.old_meter_end, data.new_meter_start)
        except ValueError as exc:
            raise AppError(422, f"{exc} (chỉ số cũ {previous})") from exc

        fields = {
            "previous_reading": previous,
            "reading": data.reading,
            "read_on": data.read_on,
            "replacement_reason": reason,
            "old_meter_end": data.old_meter_end if replaced else None,
            "new_meter_start": data.new_meter_start if replaced else None,
        }
        reading = self.repo.get_reading(hid, meter.id, period.id, for_update=True)
        before = None
        if reading is None:
            reading = self.repo.add_reading(hid, meter_id=meter.id, period_id=period.id, **fields)
        else:
            before = {"reading": reading.reading, "replacement_reason": reading.replacement_reason}
            for key, value in fields.items():
                setattr(reading, key, value)
        self.repo.add_audit_log(
            hid,
            user_id,
            "save_meter_reading",
            "meter_readings",
            reading.id,
            before=before,
            after={
                "period": f"{year}-{month:02d}",
                "previous_reading": previous,
                "reading": data.reading,
                "replacement_reason": reason,
            },
        )
        self.repo.commit()
        return self._row(meter, previous, reading)

    # --- hóa đơn điện lực (FR-ROOM-11, BR-14) ---
    @staticmethod
    def _bill_out(b: UtilityBill) -> UtilityBillOut:
        return UtilityBillOut(
            id=b.id,
            meter_id=b.meter_id,
            total_amount=b.total_amount,
            total_kwh=b.total_kwh,
            image_url=b.image_url,
            average_unit_price=calc.average_unit_price(b.total_amount, b.total_kwh),
        )

    def list_utility_bills(self, hid: int, year: int, month: int) -> list[UtilityBillOut]:
        period = self.get_or_create_period(hid, year, month)
        out = [self._bill_out(b) for b in self.repo.utility_bills_of_period(hid, period.id)]
        self.repo.commit()
        return out

    def save_utility_bill(self, hid: int, user_id: int, year: int, month: int, data: UtilityBillIn) -> UtilityBillOut:
        period = self.get_or_create_period(hid, year, month)
        if data.meter_id is not None:
            meter = self.repo.get_meter(hid, data.meter_id)
            if meter is None:
                raise not_found("Không tìm thấy đồng hồ")
            if meter.meter_type != "electric":
                raise AppError(422, "Hóa đơn điện lực chỉ gắn với đồng hồ điện")
        self._require_editable(hid, period)
        bill = self.repo.get_utility_bill(hid, period.id, data.meter_id, for_update=True)
        fields = {"total_amount": data.total_amount, "total_kwh": data.total_kwh, "image_url": data.image_url}
        before = None
        if bill is None:
            bill = self.repo.add_utility_bill(hid, period_id=period.id, meter_id=data.meter_id, **fields)
        else:
            before = {"total_amount": bill.total_amount, "total_kwh": bill.total_kwh}
            for key, value in fields.items():
                setattr(bill, key, value)
        self.repo.add_audit_log(
            hid,
            user_id,
            "save_utility_bill",
            "utility_bills",
            bill.id,
            before=before,
            after={"period": f"{year}-{month:02d}", "total_amount": data.total_amount, "total_kwh": data.total_kwh},
        )
        self.repo.commit()
        return self._bill_out(bill)
