"""Kỳ, chỉ số, hóa đơn điện lực, tạo và gửi hóa đơn.

Yêu cầu: FR-ROOM-01, 03, 04, 11, BR-01, BR-03, BR-04, BR-08, BR-14, BR-15, BR-21. Phụ trách: Tuấn.
Gồm: kỳ theo tháng lịch (BR-11), nhập chỉ số (BR-01), hóa đơn điện lực (BR-14), lập/xem/gửi hóa đơn,
bản điều chỉnh (BR-03), nợ theo lượt thuê. Hóa đơn cuối kỳ khi trả phòng: làm cùng F03 phần 2.
"""

import secrets
from datetime import UTC, date, datetime, timedelta

from app.core.clock import VN_TZ
from app.core.errors import AppError, not_found
from app.models import BillingPeriod, Meter, MeterReading, UtilityBill
from app.repositories.billing_repository import BillingRepository
from app.schemas.billing import (
    AdjustmentIn,
    FinalInvoiceIn,
    GenerateResult,
    InvoiceLineOut,
    InvoiceOut,
    MeterReadingIn,
    MeterReadingRow,
    MoveInReadingsIn,
    PeriodOut,
    SendAllResult,
    SendRentOnlyIn,
    SkippedRoom,
    UtilityBillIn,
    UtilityBillOut,
    UtilityVarianceOut,
)
from app.services import billing_calculator as calc
from app.services import invoice_builder as ib
from app.services.payment_info_service import ensure_transfer_code
from app.services.pricing import FeeScope, PriceRow, RoomRef, fee_applies, resolve_unit_price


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
        start, end = calc.month_bounds(year, month)
        return self.repo.add_period(hid, year=year, month=month, start_date=start, end_date=end)

    def period(self, hid: int, year: int, month: int) -> PeriodOut:
        period = self.get_or_create_period(hid, year, month)
        self.repo.commit()
        return PeriodOut.model_validate(period)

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
        if period.status != "open":
            raise AppError(409, "Kỳ này đã khóa, không sửa được")
        if self.repo.meter_billed_in_period(hid, period.id, meter.id):
            raise AppError(409, "Chỉ số này đã gửi trên hóa đơn; muốn sửa hãy lập bản điều chỉnh (BR-03)")
        if self.repo.has_reading_after(hid, meter.id, period):
            raise AppError(409, "Kỳ sau đã có chỉ số của đồng hồ này; sửa kỳ sau trước")
        if not period.start_date <= data.read_on <= min(period.end_date, today):
            raise AppError(422, "Ngày ghi chỉ số phải nằm trong tháng này và không sau hôm nay")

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
        house = self.repo.get_household(hid)
        if house.closing_day is None:  # BR-27: ngày chốt ghi ở lần chốt số đầu tiên
            house.closing_day = data.read_on.day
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

    # --- chỉ số lúc nhận phòng ---
    def _tenancy(self, hid: int, tenancy_id: int):
        tenancy = self.repo.get_tenancy(hid, tenancy_id)
        if tenancy is None:
            raise not_found("Không tìm thấy lượt thuê")
        return tenancy

    def _last_known(self, hid: int, meter: Meter, day: date) -> int:
        last = self.repo.latest_reading_until(hid, meter.id, day)
        return last.reading if last is not None else meter.initial_reading

    def _room_private_meters(self, hid: int, room_id: int) -> list[Meter]:
        mine = {mr.meter_id for mr in self.repo.meter_rooms(hid) if mr.room_id == room_id}
        return [m for m in self.repo.list_active_meters(hid) if m.id in mine and m.kind == "private"]

    def move_in_meters(self, hid: int, tenancy_id: int) -> list[MeterReadingRow]:
        tenancy = self._tenancy(hid, tenancy_id)
        return [
            self._row(
                m,
                self._last_known(hid, m, tenancy.start_date),
                self.repo.get_move_in_reading(hid, m.id, tenancy.id),
            )
            for m in self._room_private_meters(hid, tenancy.room_id)
        ]

    def save_move_in_readings(
        self, hid: int, user_id: int, tenancy_id: int, data: MoveInReadingsIn
    ) -> list[MeterReadingRow]:
        tenancy = self._tenancy(hid, tenancy_id)
        if tenancy.end_date is not None:
            raise AppError(409, "Lượt thuê này đã trả phòng")
        meters = {m.id: m for m in self._room_private_meters(hid, tenancy.room_id)}
        given = {r.meter_id: r.reading for r in data.readings}
        if set(given) - set(meters):
            raise AppError(422, "Chỉ nhập chỉ số cho đồng hồ riêng của phòng này")
        period = self._period_of_day(hid, tenancy.start_date)
        billed = {ln.meta["meter_id"] for ln, _ in self.repo.billed_meter_lines(hid, tenancy.id)}
        for meter_id, reading in given.items():
            meter = meters[meter_id]
            if meter_id in billed:
                raise AppError(409, f"{meter.name} đã tính tiền cho người thuê, không sửa được chỉ số lúc vào")
            previous = self._last_known(hid, meter, tenancy.start_date)
            if reading < previous:
                raise AppError(422, f"Chỉ số {meter.name} ({reading}) nhỏ hơn chỉ số cũ ({previous})")
            row = self.repo.get_move_in_reading(hid, meter_id, tenancy.id)
            fields = {
                "period_id": period.id,
                "previous_reading": previous,
                "reading": reading,
                "read_on": tenancy.start_date,
            }
            if row is None:
                self.repo.add_reading(hid, meter_id=meter_id, kind="move_in", tenancy_id=tenancy.id, **fields)
            else:
                for key, value in fields.items():
                    setattr(row, key, value)
        self.repo.add_audit_log(
            hid,
            user_id,
            "save_move_in_readings",
            "tenancies",
            tenancy.id,
            after={"readings": {str(k): v for k, v in given.items()}},
        )
        self.repo.commit()
        return self.move_in_meters(hid, tenancy.id)

    def _billed_base(
        self, hid: int, meter: Meter, tenancy, period: BillingPeriod, billed_lines
    ) -> tuple[int, date] | None:
        """(số đã thu tới, ngày của số đó) cho lượt thuê trên một đồng hồ riêng: dòng đã gửi gần nhất; chỉ số lúc
        vào ở; số đã biết tới ngày vào (người mới); hoặc số trước tháng đầu tiên từng lập hóa đơn cho lượt thuê.
        None: lượt thuê cũ chưa từng có hóa đơn trong app, tính từ lần chốt tháng trước như thường."""
        for line, month_start in billed_lines:
            if line.meta["meter_id"] == meter.id and line.meta.get("reading") is not None:
                return line.meta["reading"], calc.month_bounds(month_start.year, month_start.month)[1]
        move_in = self.repo.get_move_in_reading(hid, meter.id, tenancy.id)
        if move_in is not None:
            return move_in.reading, move_in.read_on - ONE
        previous_month = date(*calc.previous_month(period.year, period.month), 1)
        if tenancy.start_date >= previous_month:
            return self._last_known(hid, meter, tenancy.start_date), tenancy.start_date
        months = self.repo.monthly_periods_of_tenancy(hid, tenancy.id)
        if months and months[0].start_date <= period.start_date:
            last = self.repo.last_reading_before(hid, meter.id, months[0])
            return (last.reading if last else meter.initial_reading), months[0].start_date - ONE
        return None

    def _usage_since(self, hid: int, meter: Meter, base: tuple[int, date], until: date) -> tuple[int, int]:
        """(số dùng từ số đã thu tới lần chốt cuối không sau `until`, chỉ số của lần chốt đó); tính từng lần chốt
        nên đúng cả khi giữa chừng thay đồng hồ."""
        since, after = base
        rows = self.repo.period_readings_between(hid, meter.id, after, until)
        if not rows:
            return 0, since
        total = sum(calc.meter_usage(r.previous_reading, r.reading, r.old_meter_end, r.new_meter_start) for r in rows)
        return total - (since - rows[0].previous_reading), rows[-1].reading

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
        if period.status != "open":
            raise AppError(409, "Kỳ này đã khóa, không sửa được")
        if self.repo.utility_bill_billed_in_period(hid, period.id):
            raise AppError(409, "Kỳ này đã gửi tiền điện theo hóa đơn điện lực; muốn sửa hãy lập bản điều chỉnh")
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

    # =====================================================================
    # Lập hóa đơn (FR-ROOM-04, BR-03, BR-04, BR-08, BR-13..BR-18)
    # =====================================================================
    def _period_of_day(self, hid: int, day: date) -> BillingPeriod:
        return self.get_or_create_period(hid, day.year, day.month)

    def _previous_period(self, hid: int, period: BillingPeriod) -> BillingPeriod:
        return self.get_or_create_period(hid, *calc.previous_month(period.year, period.month))

    def _context(self, hid: int, meter_period: BillingPeriod | None, people: dict[int, int]) -> dict:
        """Nạp một lần mọi thứ cần để lập hóa đơn cho cả kỳ (tránh truy vấn lặp theo từng phòng, NFR-01)."""
        house = self.repo.get_household(hid)
        meters = {m.id: m for m in self.repo.list_active_meters(hid)}
        readings = {}
        bills = {}
        move_outs = {}
        if meter_period is not None:
            readings = {r.meter_id: r for r in self.repo.readings_of_period(hid, meter_period.id)}
            # chỉ số trả phòng giữa kỳ: người ở sau chỉ trả từ số này (lấy lần trả phòng muộn nhất của kỳ)
            move_outs = {r.meter_id: r for r in self.repo.move_out_readings_of_period(hid, meter_period.id)}
            bills = {b.meter_id: b for b in self.repo.utility_bills_of_period(hid, meter_period.id)}
        meter_rooms = [mr for mr in self.repo.meter_rooms(hid) if mr.meter_id in meters]
        rooms = {r.id: r for r in self.repo.all_rooms(hid)}
        return {
            "house": house,
            "fees": self.repo.fee_templates(hid),
            "prices": price_rows_by_template(self.repo.fee_prices(hid)),
            "room_fees": {(rf.room_id, rf.fee_template_id): rf.enabled for rf in self.repo.room_fees(hid)},
            "meters": meters,
            "meter_rooms": meter_rooms,
            "readings": readings,
            "move_outs": move_outs,
            "bills": bills,
            "rooms": rooms,
            "people": people,
            "vehicle_types": {v.id: v for v in self.repo.vehicle_types(hid)},
        }

    @staticmethod
    def _fees_for_room(ctx: dict, room, price_day: date) -> list[ib.FeeInput]:
        ref = RoomRef(room.id, room.building_id, room.floor_id, room.type)
        out = []
        for f in ctx["fees"]:
            scope = FeeScope(f.scope_type, f.building_id, f.floor_id)
            if not fee_applies(scope, ref, ctx["room_fees"].get((room.id, f.id))):
                continue
            price = resolve_unit_price(ctx["prices"].get(f.id, []), ref, price_day)
            out.append(
                ib.FeeInput(f.id, f.name, f.calc_method, f.meter_type, f.prorate, price, f.sort_order, f.is_rent)
            )
        return out

    @staticmethod
    def _meter_shares(ctx: dict, room_id: int, billed: dict | None = None) -> list[ib.MeterShare]:
        shares = []
        for mr in [x for x in ctx["meter_rooms"] if x.room_id == room_id]:
            meter = ctx["meters"][mr.meter_id]
            members = [x for x in ctx["meter_rooms"] if x.meter_id == meter.id]

            def weight(x, meter=meter):
                room = ctx["rooms"].get(x.room_id)
                people = ctx["people"].get(x.room_id, 1 if room is not None and room.type == "family" else 0)
                return ib.split_weight(meter.split_method, people, x.ratio_bp)

            total = sum(weight(x) for x in members) if meter.kind == "shared" else 1
            mine = weight(mr) if meter.kind == "shared" else 1
            r = ctx["readings"].get(meter.id)
            mo = ctx["move_outs"].get(meter.id)
            usage = None
            previous = r.previous_reading if r else None
            if r is not None and mo is not None and r.replacement_reason is None and r.reading >= mo.reading:
                previous = mo.reading
                usage = r.reading - mo.reading
            elif r is not None:
                usage = calc.meter_usage(r.previous_reading, r.reading, r.old_meter_end, r.new_meter_start)
            if r is not None and meter.id in (billed or {}):
                previous, usage = billed[meter.id]  # tính từ số đã thu tới, gồm phần chưa thu của tháng trước
            if total <= 0 or mine <= 0:
                continue
            shares.append(
                ib.MeterShare(
                    meter.id,
                    meter.name,
                    meter.meter_type,
                    meter.pricing_mode,
                    usage,
                    mine,
                    total,
                    previous,
                    r.reading if r else None,
                )
            )
        return shares

    def _vehicles(self, ctx: dict, vehicles, span: ib.Span) -> list[ib.VehicleInput]:
        counts: dict[int, int] = {}
        for v in vehicles:
            if v.start_date < span.end and (v.end_date is None or v.end_date > span.start):
                counts[v.vehicle_type_id] = counts.get(v.vehicle_type_id, 0) + 1
        out = []
        for type_id, count in sorted(counts.items()):
            vt = ctx["vehicle_types"].get(type_id)
            if vt is not None:
                out.append(ib.VehicleInput(vt.name, vt.monthly_price, count))
        return out

    def _fixed_part(self, ctx: dict, room, tenancy, vehicles, period: BillingPeriod, span: ib.Span, which: str):
        """Phí cố định của `period` cho khoảng `span`. which: all | rent (chỉ tiền phòng) | other (trừ tiền phòng)."""
        period_days = (period.end_date - period.start_date).days + 1
        fees = self._fees_for_room(ctx, room, period.start_date)
        if which == "rent":
            fees = [f for f in fees if f.is_rent]
        elif which == "other":
            fees = [f for f in fees if not f.is_rent]
        veh = self._vehicles(ctx, vehicles, span) if which != "rent" else []
        return ib.fixed_fee_lines(fees, span, period_days, tenancy.people_count, veh)

    def _rent_paid_until(
        self,
        hid: int,
        tenancy_id: int,
        before: date,
        exclude_invoice_id: int | None = None,
        sent_only: bool = False,
    ):
        """Ngày (không tính) mà tiền phòng đã thu tới, từ các dòng tiền phòng bắt đầu trước `before`."""
        paid = None
        for inv in self.repo.invoices_of_tenancy(hid, tenancy_id):
            if inv.kind not in ("monthly", "move_in") or inv.id == exclude_invoice_id:
                continue
            if sent_only and inv.status == "draft":
                continue
            for ln in self.repo.lines_of(hid, [inv.id]):
                meta = ln.meta or {}
                if meta.get("rent") and meta.get("from") and meta["from"] < before.isoformat():
                    to = date.fromisoformat(meta["to"])
                    paid = to if paid is None else max(paid, to)
        return paid

    def _later_monthly_sent(self, hid: int, tenancy_id: int, period: BillingPeriod) -> bool:
        return any(
            inv.kind == "monthly"
            and inv.status != "draft"
            and self.repo.get_period_by_id(hid, inv.period_id).start_date > period.start_date
            for inv in self.repo.invoices_of_tenancy(hid, tenancy_id)
        )

    def _draft_has_rent(self, hid: int, tenancy_id: int, month: BillingPeriod) -> bool:
        first, last = month.start_date.isoformat(), month.end_date.isoformat()
        return any(
            (ln.meta or {}).get("rent") and first <= ln.meta.get("from", "") <= last
            for inv in self.repo.invoices_of_tenancy(hid, tenancy_id)
            if inv.kind in ("monthly", "move_in") and inv.status == "draft"
            for ln in self.repo.lines_of(hid, [inv.id])
        )

    def _billed_lines(self, hid: int, tenancy_id: int) -> list:
        """Các dòng đã gửi cho người thuê trên hóa đơn tháng và hóa đơn vào ở."""
        return [
            ln
            for inv in self.repo.invoices_of_tenancy(hid, tenancy_id)
            if inv.kind in ("monthly", "move_in") and inv.status not in ("draft", "cancelled")
            for ln in self.repo.lines_of(hid, [inv.id])
        ]

    def _fee_labels_billed(self, hid: int, tenancy_id: int, month: BillingPeriod) -> set[str]:
        """Phí cố định (không phải tiền phòng) của tháng `month` đã gửi, để không thu lại."""
        first, last = month.start_date.isoformat(), month.end_date.isoformat()
        return {
            ln.label
            for ln in self._billed_lines(hid, tenancy_id)
            if ln.meta and not ln.meta.get("rent") and first <= ln.meta.get("from", "") <= last
        }

    def _monthly_built(
        self,
        hid: int,
        ctx: dict,
        room,
        tenancy,
        vehicles,
        period: BillingPeriod,
        used_period: BillingPeriod,
        invoice_id: int | None,
        with_meters: bool = True,
    ) -> ib.Built:
        """Hóa đơn tổng của tháng `period` (BA §5.6): tiền phòng thu trước, phí cố định thu sau của `used_period`
        (tháng trước), điện nước theo chỉ số chốt trong tháng `period`. Tháng vào ở không thu điện nước."""
        end = tenancy.end_date or date.max
        paid = self._rent_paid_until(hid, tenancy.id, period.end_date + ONE, invoice_id)
        rent_span = ib.Span(
            max(tenancy.start_date, period.start_date, paid or period.start_date), min(end, period.end_date + ONE)
        )
        used_span = ib.Span(max(tenancy.start_date, used_period.start_date), min(end, used_period.end_date + ONE))
        rent = self._fixed_part(ctx, room, tenancy, [], period, rent_span, "rent")
        other = self._fixed_part(ctx, room, tenancy, vehicles, used_period, used_span, "other")
        charged = self._fee_labels_billed(hid, tenancy.id, used_period)
        other_lines = [ln for ln in other.lines if ln.label not in charged]
        built = ib.Built(lines=rent.lines + other_lines, warnings=rent.warnings + other.warnings)
        if not with_meters or self._later_monthly_sent(hid, tenancy.id, period):
            return built  # điện nước đã nằm trên (hoặc dồn tiếp sau) hóa đơn tháng sau

        fees = self._fees_for_room(ctx, room, period.start_date)
        billed_lines = self.repo.billed_meter_lines(hid, tenancy.id)
        since = {}
        for mr in ctx["meter_rooms"]:
            meter = ctx["meters"][mr.meter_id]
            current = ctx["readings"].get(meter.id)
            if mr.room_id != room.id or meter.kind != "private" or current is None:
                continue
            base = self._billed_base(hid, meter, tenancy, period, billed_lines)
            if base is None:
                continue
            usage, last = self._usage_since(hid, meter, base, period.end_date)
            if last != current.reading:  # lần chốt này ghi trước ngày của số đã thu
                usage = current.reading - base[0]
            if usage < 0:
                built.warnings.append(
                    f"Chỉ số {meter.name} thấp hơn số đã tính ({base[0]}), kiểm tra lại chỉ số lúc nhận phòng"
                )
                usage = None
            since[meter.id] = (base[0], usage)
        shares = self._meter_shares(ctx, room.id, since)
        if tenancy.start_date >= period.start_date:  # tháng vào ở: số dùng dồn sang tháng sau
            skipped_types = {s.meter_type for s in shares if ctx["meters"][s.meter_id].kind == "private"}
            shares = [s for s in shares if ctx["meters"][s.meter_id].kind != "private"]
            skipped_types -= {s.meter_type for s in shares}
            fees = [f for f in fees if f.meter_type not in skipped_types]
        house_bill = ctx["bills"].get(None)
        # hóa đơn điện lực riêng của đồng hồ (nếu có) ưu tiên hơn hóa đơn chung cả nhà
        per_meter = [ctx["bills"].get(s.meter_id) for s in shares if s.pricing_mode == "utility_bill"]
        bill = next((b for b in per_meter if b is not None), house_bill)
        bill_in = ib.UtilityBillInput(bill.total_amount, bill.total_kwh) if bill else None
        meters = ib.meter_fee_lines(fees, shares, bill_in)
        built.lines += meters.lines
        built.warnings += meters.warnings
        return built

    def _save_draft(self, hid: int, invoice, built: ib.Built, rounding: str, **create_fields):
        if rounding == "line":
            ib.round_lines(built.lines)
        subtotal, adjust, total = ib.totals(built.lines, rounding)
        fields = {"subtotal": subtotal, "rounding_adjustment": adjust, "total": total, "warnings": built.warnings}
        if invoice is None:
            invoice = self.repo.add_invoice(hid, status="draft", **create_fields, **fields)
        else:
            for key, value in {**create_fields, **fields}.items():
                setattr(invoice, key, value)
        lines = [
            {
                "fee_template_id": ln.fee_template_id,
                "label": ln.label,
                "quantity": ln.quantity,
                "unit_price": ln.unit_price,
                "days": ln.days,
                "period_days": ln.period_days,
                "amount": ln.amount,
                "meta": ln.meta,
                "sort_order": ln.sort_order,
            }
            for ln in built.lines
        ]
        self.repo.replace_lines(hid, invoice, lines)
        return invoice

    def generate(self, hid: int, user_id: int, year: int, month: int, today: date) -> GenerateResult:
        """Tạo/cập nhật hóa đơn Nháp của tháng cho mọi phòng cho thuê (BR-08). Bấm lại không sinh trùng.

        Hóa đơn tháng M (BA §5.6): tiền phòng tháng M (thu trước, trừ phần đã thu lúc vào ở) + phí cố định
        tháng M−1 (thu sau) + điện nước theo chỉ số chốt trong tháng M.
        Lượt thuê đã kết thúc trước hết tháng M dùng hóa đơn cuối kỳ khi trả phòng.
        """
        period = self.get_or_create_period(hid, year, month)
        if period.status != "open":
            raise AppError(409, "Kỳ này đã khóa")
        if period.start_date > today + timedelta(days=31):
            raise AppError(422, "Chưa tới kỳ này, chưa lập hóa đơn được")
        house = self.repo.get_household(hid)
        used_period = self._previous_period(hid, period)

        tenancies = list(self.repo.tenancies_overlapping(hid, period.end_date, period.end_date))
        by_room = {t.room_id: t for t in tenancies}
        vehicles = self.repo.vehicles_of(hid, [t.id for t in tenancies])
        ctx = self._context(hid, period, {t.room_id: t.people_count for t in tenancies})

        invoices, skipped = [], []
        for room in self.repo.rental_rooms(hid):
            tenancy = by_room.get(room.id)
            if tenancy is None:
                skipped.append(SkippedRoom(room_id=room.id, room_code=room.code, reason="Phòng trống trong kỳ"))
                continue
            final = self.repo.get_tenancy_invoice(hid, tenancy.id, "final")
            if final is not None and final.status not in ("draft", "cancelled"):
                reason = "Đã có hóa đơn cuối khi trả phòng"
                skipped.append(SkippedRoom(room_id=room.id, room_code=room.code, reason=reason))
                continue
            existing = self.repo.get_monthly_invoice(hid, tenancy.id, period.id)
            if tenancy.start_date >= period.start_date and (existing is None or existing.status == "draft"):
                move_in = self.repo.get_tenancy_invoice(hid, tenancy.id, "move_in")
                if existing is not None:
                    existing.status = "cancelled"
                if move_in is not None and move_in.status != "draft":
                    reason = "Đã gửi hóa đơn vào ở"
                    skipped.append(SkippedRoom(room_id=room.id, room_code=room.code, reason=reason))
                    continue
                invoices.append(self._build_move_in(hid, tenancy, move_in))
                continue
            if existing is not None and existing.status != "draft":
                skipped.append(SkippedRoom(room_id=room.id, room_code=room.code, reason="Hóa đơn đã gửi"))
                continue
            mine = [v for v in vehicles if v.tenancy_id == tenancy.id]
            built = self._monthly_built(
                hid, ctx, room, tenancy, mine, period, used_period, existing.id if existing is not None else None
            )
            if not built.lines and not built.warnings:
                if existing is not None:  # nháp không còn khoản nào
                    existing.status = "cancelled"
                skipped.append(SkippedRoom(room_id=room.id, room_code=room.code, reason="Chưa có khoản phải thu"))
                continue
            inv = self._save_draft(
                hid,
                existing,
                built,
                house.rounding,
                period_id=period.id,
                room_id=room.id,
                tenancy_id=tenancy.id,
                kind="monthly",
                due_date=None,  # tính lúc gửi
            )
            invoices.append(inv)
        self.repo.add_audit_log(
            hid,
            user_id,
            "generate_invoices",
            "invoices",
            None,
            after={"period": f"{year}-{month:02d}", "count": len(invoices)},
        )
        self.repo.commit()
        return GenerateResult(invoices=self._outs(hid, invoices, today), skipped=skipped)

    def move_in_invoice(self, hid: int, user_id: int, tenancy_id: int, today: date) -> InvoiceOut:
        """Hóa đơn lúc vào ở: tiền phòng của tháng vào ở, vào giữa tháng tính theo ngày (BR-15). Hạn đóng là
        ngày vào ở. Phí cố định của tháng này thu sau, ở hóa đơn tháng kế tiếp."""
        tenancy = self.repo.get_tenancy(hid, tenancy_id)
        if tenancy is None:
            raise not_found("Không tìm thấy lượt thuê")
        existing = self.repo.get_tenancy_invoice(hid, tenancy.id, "move_in")
        if existing is not None and existing.status != "draft":
            return self._outs(hid, [existing], today)[0]
        period = self._period_of_day(hid, tenancy.start_date)
        monthly = self.repo.get_monthly_invoice(hid, tenancy.id, period.id)
        if monthly is not None:
            if any((ln.meta or {}).get("rent") for ln in self.repo.lines_of(hid, [monthly.id])):
                if monthly.status != "draft":
                    raise AppError(409, "Tiền phòng tháng vào ở đã gửi trên hóa đơn tháng, không lập hóa đơn vào ở")
                self._cancel(hid, user_id, monthly, "Thay bằng hóa đơn vào ở")
        inv = self._build_move_in(hid, tenancy, existing)
        self.repo.add_audit_log(hid, user_id, "move_in_invoice", "invoices", inv.id, after={"total": inv.total})
        self.repo.commit()
        return self._outs(hid, [inv], today)[0]

    def _build_move_in(self, hid: int, tenancy, existing):
        """Nháp hóa đơn vào ở: cọc và tiền phòng từ ngày vào tới hết tháng."""
        house = self.repo.get_household(hid)
        period = self._period_of_day(hid, tenancy.start_date)
        room = self.repo.get_room(hid, tenancy.room_id)
        ctx = self._context(hid, None, {room.id: tenancy.people_count})
        span = ib.Span(tenancy.start_date, period.end_date + ONE)
        built = self._fixed_part(ctx, room, tenancy, [], period, span, "rent")
        if not built.lines and not built.warnings:
            built.warnings.append("Phòng chưa có giá tiền phòng")
        if tenancy.deposit > 0:  # tiền cọc không phải khoản phí
            deposit = tenancy.deposit
            built.lines.insert(0, ib.Line(None, DEPOSIT_LABEL, 1, deposit, deposit, meta={"deposit": True}))
        return self._save_draft(
            hid,
            existing,
            built,
            house.rounding,
            period_id=period.id,
            room_id=room.id,
            tenancy_id=tenancy.id,
            kind="move_in",
            due_date=tenancy.start_date,
        )

    # --- hóa đơn cuối kỳ khi trả phòng (FR-ROOM-09, BR-15, BR-20) ---
    def create_final_invoice(
        self, hid: int, user_id: int, tenancy_id: int, data: FinalInvoiceIn, today: date
    ) -> InvoiceOut:
        """Lập (Nháp) hóa đơn cuối kỳ và lưu ngay.

        Chốt trả phòng (F03) dùng build_final_invoice trong cùng transaction.
        """
        inv = self.build_final_invoice(hid, user_id, tenancy_id, data, today)
        self.repo.commit()
        return self._outs(hid, [inv], today)[0]

    def _private_meters(self, ctx: dict, room_id: int):
        return [
            ctx["meters"][mr.meter_id]
            for mr in ctx["meter_rooms"]
            if mr.room_id == room_id and ctx["meters"][mr.meter_id].kind == "private"
        ]

    def _move_out_base(self, hid: int, meter, period: BillingPeriod, tenancy, end: date) -> tuple[int, int, int]:
        """Trả phòng: (số đã thu tới, số dùng tới lần chốt cuối, chỉ số lần chốt cuối). Phần chưa thu (gửi trước,
        hủy nháp) được tính; người ở trước đã trả phòng trong tháng thì tính từ số của họ."""
        base = self._billed_base(hid, meter, tenancy, period, self.repo.billed_meter_lines(hid, tenancy.id))
        if base is None:
            last = self.repo.last_reading_before(hid, meter.id, period)
            base = (last.reading if last else meter.initial_reading), period.start_date - ONE
        for r in self.repo.move_out_readings_of_period(hid, period.id):
            if r.meter_id == meter.id and r.read_on < end and r.tenancy_id != tenancy.id and r.reading > base[0]:
                base = r.reading, r.read_on
        usage, last_reading = self._usage_since(hid, meter, base, end)
        return base[0], usage, last_reading

    @staticmethod
    def _last_billed_day(tenancy, end: date) -> date:
        """BR-15: không tính ngày trả phòng, nên ngày ở cuối cùng là hôm trước."""
        return max(end - ONE, tenancy.start_date)

    def final_meters(self, hid: int, tenancy_id: int, end_date: date) -> list[MeterReadingRow]:
        """Đồng hồ riêng của phòng kèm chỉ số cũ, để nhập chỉ số ngày trả phòng."""
        tenancy = self.repo.get_tenancy(hid, tenancy_id)
        if tenancy is None:
            raise not_found("Không tìm thấy lượt thuê")
        period = self._period_of_day(hid, self._last_billed_day(tenancy, end_date))
        ctx = self._context(hid, None, {})
        rows = [
            self._row(m, self._move_out_base(hid, m, period, tenancy, end_date)[0], None)
            for m in self._private_meters(ctx, tenancy.room_id)
        ]
        self.repo.commit()
        return rows

    def build_final_invoice(
        self, hid: int, user_id: int, tenancy_id: int, data: FinalInvoiceIn, today: date, credit_unused: bool = True
    ):
        """Hóa đơn cuối kỳ: điện nước từ chỉ số kỳ trước đến chỉ số ghi ngày trả phòng, phí cố định
        tính đến ngày trả phòng trừ phần đã thu trước của kỳ đó (kiểu thu trước có thể ra số âm = trả lại).

        Gọi lại khi còn Nháp thì lập lại (sửa chỉ số); đã gửi thì không sửa (BR-03).
        """
        tenancy = self.repo.get_tenancy(hid, tenancy_id)
        if tenancy is None:
            raise not_found("Không tìm thấy lượt thuê")
        end = data.end_date
        if end < tenancy.start_date or end > today:
            raise AppError(422, "Ngày trả phòng phải từ ngày vào ở đến hôm nay")
        if tenancy.end_date is not None and tenancy.end_date != end:
            raise AppError(409, "Lượt thuê đã chốt trả phòng ngày khác")
        existing = self.repo.get_tenancy_invoice(hid, tenancy.id, "final")
        if existing is not None and existing.status != "draft":
            raise AppError(409, "Hóa đơn cuối kỳ đã gửi; muốn sửa hãy lập bản điều chỉnh")
        house = self.repo.get_household(hid)
        period = self._period_of_day(hid, self._last_billed_day(tenancy, end))
        if period.status != "open":
            raise AppError(409, "Kỳ chứa ngày trả phòng đã khóa")
        room = self.repo.get_room(hid, tenancy.room_id)

        # 1. chỉ số ngày trả phòng của các đồng hồ riêng của phòng
        ctx = self._context(hid, None, {room.id: tenancy.people_count})
        given = {r.meter_id: r.reading for r in data.readings}
        private = self._private_meters(ctx, room.id)
        if set(given) - {m.id for m in private}:
            raise AppError(422, "Chỉ nhập chỉ số cho đồng hồ riêng của phòng này")
        shares = []
        for meter in private:
            previous, used, last = self._move_out_base(hid, meter, period, tenancy, end)
            reading = given.get(meter.id)
            if reading is not None and (reading < last or used + reading - last < 0):
                raise AppError(422, f"Chỉ số {meter.name} ({reading}) nhỏ hơn chỉ số cũ ({last})")
            if reading is not None:
                row = self.repo.get_move_out_reading(hid, meter.id, tenancy.id)
                fields = {"period_id": period.id, "previous_reading": previous, "reading": reading, "read_on": end}
                if row is None:
                    self.repo.add_reading(hid, meter_id=meter.id, kind="move_out", tenancy_id=tenancy.id, **fields)
                else:
                    for key, value in fields.items():
                        setattr(row, key, value)
            shares.append(
                ib.MeterShare(
                    meter.id,
                    meter.name,
                    meter.meter_type,
                    meter.pricing_mode,
                    None if reading is None else used + reading - last,
                    previous_reading=previous,
                    reading=reading,
                )
            )
        bill = self.repo.get_utility_bill(hid, period.id, None)
        meter_fees = self._fees_for_room(ctx, room, period.start_date)
        meters_part = ib.meter_fee_lines(
            meter_fees, shares, ib.UtilityBillInput(bill.total_amount, bill.total_kwh) if bill else None
        )

        # 2. tiền phòng và phí cố định đến ngày trả phòng, trừ phần đã thu; cả phí tháng trước chưa thu
        vehicles = self.repo.vehicles_of(hid, [tenancy.id])
        billed_lines = self._billed_lines(hid, tenancy.id)
        refund_rent = credit_unused and house.prepaid_refund_mode == "refund_by_days"
        lines, warnings = [], []
        months = [(period, True)]
        previous_period = self._previous_period(hid, period)
        if tenancy.start_date <= previous_period.end_date:
            months.insert(0, (previous_period, False))
        # tháng sau ngày ở cuối mà hóa đơn đã gửi (vd trả ngày 1 sau khi đã thu tiền phòng tháng đó): hoàn lại
        later = sorted(
            {
                (ln.meta["from"][:4], ln.meta["from"][5:7])
                for ln in billed_lines
                if ln.meta and ln.meta.get("from", "") > period.end_date.isoformat()
            }
        )
        months += [(self.get_or_create_period(hid, int(y), int(m)), True) for y, m in later]
        for month_period, with_rent in months:
            with_rent = with_rent or self._draft_has_rent(hid, tenancy.id, month_period)
            span = ib.Span(max(tenancy.start_date, month_period.start_date), min(end, month_period.end_date + ONE))
            due = self._fixed_part(ctx, room, tenancy, vehicles, month_period, span, "other")
            if with_rent:
                # tiền phòng: bỏ phần đã thu từ hóa đơn bắt đầu trước tháng này
                paid = self._rent_paid_until(hid, tenancy.id, month_period.start_date, sent_only=True)
                rent_span = ib.Span(max(span.start, paid or span.start), span.end)
                rent = self._fixed_part(ctx, room, tenancy, [], month_period, rent_span, "rent")
                due = ib.Built(lines=rent.lines + due.lines, warnings=rent.warnings + due.warnings)
            suffix = "" if month_period.id == period.id else f" (tháng {month_period.month}/{month_period.year})"
            if house.rounding == "line":  # phần đã thu đã làm tròn, làm tròn cùng cách rồi mới trừ
                ib.round_lines(due.lines)
            billed: dict[str, int] = {}
            rent_labels = set()
            first, last = month_period.start_date.isoformat(), month_period.end_date.isoformat()
            for ln in billed_lines:
                meta = ln.meta or {}
                if meta.get("from") and first <= meta["from"] <= last and (with_rent or not meta.get("rent")):
                    billed[ln.label] = billed.get(ln.label, 0) + ln.amount
                    if meta.get("rent"):
                        rent_labels.add(ln.label)
            for ln in due.lines:
                diff = ln.amount - billed.pop(ln.label, 0)
                if diff == 0:
                    continue
                ln.amount = diff
                if diff < 0:
                    is_rent = bool((ln.meta or {}).get("rent"))
                    if not (refund_rent if is_rent else credit_unused):
                        continue
                    ln.label = f"{ln.label} (trả lại ngày chưa ở)"
                ln.label += suffix
                lines.append(ln)
            for label, amount in billed.items():  # khoản đã thu trước mà nay không còn (vd đã gỡ xe)
                if refund_rent if label in rent_labels else credit_unused:
                    lines.append(ib.Line(None, f"{label} (trả lại){suffix}", 1, -amount, -amount))
            warnings += due.warnings
        fee = house.move_out_cleaning_fee or 0
        if fee > 0 and not data.cleaning_waived:  # phí vệ sinh khi trả phòng, cài theo hộ
            lines.append(ib.Line(None, CLEANING_LABEL, 1, fee, fee, sort_order=900))
        built = ib.Built(lines=lines + meters_part.lines, warnings=warnings + meters_part.warnings)
        inv = self._save_draft(
            hid,
            existing,
            built,
            house.rounding,
            period_id=period.id,
            room_id=room.id,
            tenancy_id=tenancy.id,
            kind="final",
            due_date=None,  # tính lúc gửi
        )
        self.repo.add_audit_log(
            hid,
            user_id,
            "final_invoice",
            "invoices",
            inv.id,
            after={"end_date": end.isoformat(), "total": inv.total, "readings": {str(k): v for k, v in given.items()}},
        )
        return inv

    def send_final_invoice(self, hid: int, user_id: int, inv) -> None:
        """Gửi hóa đơn cuối kỳ trong transaction chốt trả phòng; còn cảnh báo thì không gửi được."""
        if inv.warnings:
            raise AppError(409, "Chưa lập được hóa đơn cuối kỳ: " + "; ".join(inv.warnings))
        if inv.status == "draft":
            self._send(hid, user_id, inv, datetime.now(UTC))

    # --- xem, gửi, điều chỉnh ---
    def _outs(self, hid: int, invoices, today: date) -> list[InvoiceOut]:
        lines = self.repo.lines_of(hid, [i.id for i in invoices])
        rooms = {r.id: r for r in self.repo.all_rooms(hid)} if invoices else {}
        names = {}
        out = []
        for inv in invoices:
            if inv.tenancy_id not in names:
                t = self.repo.get_tenancy(hid, inv.tenancy_id)
                names[inv.tenancy_id] = t.display_name if t else ""
            overdue = (
                inv.status in ("sent", "partially_paid")
                and inv.due_date is not None
                and inv.due_date < today
                and inv.paid_amount < inv.total
            )
            out.append(
                InvoiceOut(
                    id=inv.id,
                    period_id=inv.period_id,
                    room_id=inv.room_id,
                    room_code=rooms[inv.room_id].code if inv.room_id in rooms else "",
                    tenancy_id=inv.tenancy_id,
                    tenant_name=names[inv.tenancy_id],
                    kind=inv.kind,
                    adjusts_invoice_id=inv.adjusts_invoice_id,
                    status=inv.status,
                    display_status="overdue" if overdue else inv.status,
                    subtotal=inv.subtotal,
                    rounding_adjustment=inv.rounding_adjustment,
                    total=inv.total,
                    paid_amount=inv.paid_amount,
                    due_date=inv.due_date,
                    sent_at=inv.sent_at.isoformat() if inv.sent_at else None,
                    warnings=list(inv.warnings or []),
                    note=inv.note,
                    lines=[InvoiceLineOut.model_validate(ln) for ln in lines if ln.invoice_id == inv.id],
                )
            )
        return out

    def list_invoices(self, hid: int, year: int, month: int, today: date) -> list[InvoiceOut]:
        period = self.get_or_create_period(hid, year, month)
        out = self._outs(hid, self.repo.invoices_of_period(hid, period.id), today)
        self.repo.commit()
        return out

    def get_invoice(self, hid: int, invoice_id: int, today: date) -> InvoiceOut:
        inv = self.repo.get_invoice(hid, invoice_id)
        if inv is None:
            raise not_found("Không tìm thấy hóa đơn")
        return self._outs(hid, [inv], today)[0]

    def _send_blocker(self, hid: int, inv) -> str | None:
        """Lý do không gửi được nháp: số liệu đã cũ (gửi sẽ thu hai lần) hoặc còn tiền cọc chưa thu."""
        if inv.kind == "final":
            move_in = self.repo.get_tenancy_invoice(hid, inv.tenancy_id, "move_in")
            if move_in is not None and move_in.status == "draft":
                return "Còn hóa đơn vào ở chưa gửi (có tiền cọc): hãy gửi hoặc hủy trước khi chốt trả phòng"
        if inv.kind != "monthly":
            return None
        lines = [ln for ln in self.repo.lines_of(hid, [inv.id]) if "meter_id" in (ln.meta or {})]
        if not lines:
            return None
        period = self.repo.get_period_by_id(hid, inv.period_id)
        final = self.repo.get_tenancy_invoice(hid, inv.tenancy_id, "final")
        if (final is not None and final.status != "draft") or self._later_monthly_sent(hid, inv.tenancy_id, period):
            return "Điện nước của hóa đơn này đã được tính ở hóa đơn sau: hãy lập lại hóa đơn"
        tenancy = self._tenancy(hid, inv.tenancy_id)
        billed_lines = self.repo.billed_meter_lines(hid, tenancy.id)
        for ln in lines:
            meter = self.repo.get_meter(hid, ln.meta["meter_id"])
            if meter is None or meter.kind != "private":
                continue
            base = self._billed_base(hid, meter, tenancy, period, billed_lines)
            if base is not None and ln.meta.get("previous") != base[0]:
                return "Số điện nước đã thu đã thay đổi từ lúc lập: hãy lập lại hóa đơn"
        return None

    def _send(self, hid: int, user_id: int, inv, now: datetime) -> None:
        blocker = self._send_blocker(hid, inv)
        if blocker:
            raise AppError(409, blocker)
        inv.status = "sent"
        inv.sent_at = now
        if inv.public_token is None:
            inv.public_token = secrets.token_urlsafe(32)
        ensure_transfer_code(self.repo, hid, inv)  # BR-05: mã chuyển khoản cấp một lần lúc gửi
        if inv.kind == "final":
            self._cancel_drafts_before_final(hid, user_id, inv)
        if inv.due_date is None:
            inv.due_date = calc.due_date(now.astimezone(VN_TZ).date(), self.repo.get_household(hid).due_days)
        self.repo.add_audit_log(
            hid,
            user_id,
            "send_invoice",
            "invoices",
            inv.id,
            before={"status": "draft"},
            after={"status": "sent", "total": inv.total},
        )

    def send(self, hid: int, user_id: int, invoice_id: int, today: date) -> InvoiceOut:
        inv = self.repo.get_invoice(hid, invoice_id, for_update=True)
        if inv is None:
            raise not_found("Không tìm thấy hóa đơn")
        if inv.status == "cancelled":
            raise AppError(409, "Hóa đơn đã hủy")
        if inv.status != "draft":
            raise AppError(409, "Hóa đơn đã gửi rồi")
        if inv.warnings:
            raise AppError(409, "Chưa gửi được: " + "; ".join(inv.warnings))
        self._send(hid, user_id, inv, datetime.now(UTC))
        self.repo.commit()
        return self._outs(hid, [inv], today)[0]

    def send_all(self, hid: int, user_id: int, year: int, month: int, today: date) -> SendAllResult:
        """Gửi mọi hóa đơn Nháp đã đủ dữ liệu của kỳ; hóa đơn còn cảnh báo giữ ở Nháp (BR-14)."""
        period = self.get_or_create_period(hid, year, month)
        now = datetime.now(UTC)
        sent, not_ready = [], []
        for inv in self.repo.invoices_of_period(hid, period.id):
            if inv.status != "draft":
                continue
            locked = self.repo.get_invoice(hid, inv.id, for_update=True)
            if locked.status != "draft":  # người khác vừa hủy hoặc gửi
                continue
            if locked.warnings or self._send_blocker(hid, locked):
                not_ready.append(locked)
                continue
            self._send(hid, user_id, locked, now)
            sent.append(locked)
        self.repo.commit()
        return SendAllResult(sent=self._outs(hid, sent, today), not_ready=self._outs(hid, not_ready, today))

    def add_adjustment(self, hid: int, user_id: int, invoice_id: int, data: AdjustmentIn, today: date) -> InvoiceOut:
        """BR-03: hóa đơn đã gửi không sửa; tạo bản điều chỉnh (Nháp) trỏ về hóa đơn gốc, gửi như hóa đơn thường."""
        original = self.repo.get_invoice(hid, invoice_id, for_update=True)
        if original is None:
            raise not_found("Không tìm thấy hóa đơn")
        if original.status == "cancelled":
            raise AppError(409, "Hóa đơn đã hủy")
        if original.status == "draft":
            raise AppError(409, "Hóa đơn còn Nháp: lập lại hóa đơn thay vì điều chỉnh")
        if original.kind == "adjustment":
            raise AppError(409, "Hãy điều chỉnh trên hóa đơn gốc")
        note = data.note.strip()
        if not note:
            raise AppError(422, "Điều chỉnh phải ghi lý do")
        line = ib.Line(None, data.label.strip(), 1, data.amount, data.amount)
        inv = self._save_draft(
            hid,
            None,
            ib.Built(lines=[line]),
            "none",
            period_id=original.period_id,
            room_id=original.room_id,
            tenancy_id=original.tenancy_id,
            kind="adjustment",
            adjusts_invoice_id=original.id,
            due_date=None,  # tính lúc gửi
            note=note,
        )
        self.repo.add_audit_log(
            hid,
            user_id,
            "adjust_invoice",
            "invoices",
            original.id,
            after={"adjustment_id": inv.id, "amount": data.amount, "note": note},
        )
        self.repo.commit()
        return self._outs(hid, [inv], today)[0]

    # --- hủy nháp, gửi trước tiền phòng ---
    def _cancel(self, hid: int, user_id: int, inv, reason: str) -> None:
        inv.status = "cancelled"
        self.repo.add_audit_log(
            hid,
            user_id,
            "cancel_invoice",
            "invoices",
            inv.id,
            before={"status": "draft"},
            after={"status": "cancelled", "reason": reason},
        )

    def _cancel_drafts_before_final(self, hid: int, user_id: int, final) -> None:
        """Hóa đơn cuối đã gồm mọi khoản chưa thu: hủy nháp tháng từ tháng trước trở đi, để không thu hai lần."""
        period = self.repo.get_period_by_id(hid, final.period_id)
        since = date(*calc.previous_month(period.year, period.month), 1)
        for inv in self.repo.invoices_of_tenancy(hid, final.tenancy_id):
            if inv.kind == "monthly" and inv.status == "draft":
                inv = self.repo.get_invoice(hid, inv.id, for_update=True)
                if inv.status == "draft" and self.repo.get_period_by_id(hid, inv.period_id).start_date >= since:
                    self._cancel(hid, user_id, inv, "Đã gộp vào hóa đơn cuối khi trả phòng")

    def cancel(self, hid: int, user_id: int, invoice_id: int, today: date) -> InvoiceOut:
        inv = self.repo.get_invoice(hid, invoice_id, for_update=True)
        if inv is None:
            raise not_found("Không tìm thấy hóa đơn")
        if inv.status != "draft":
            raise AppError(409, "Chỉ hủy được hóa đơn còn Nháp")
        self._cancel(hid, user_id, inv, "Chủ nhà hủy")
        self.repo.commit()
        return self._outs(hid, [inv], today)[0]

    def send_rent_only(self, hid: int, user_id: int, invoice_id: int, data: SendRentOnlyIn, today: date) -> InvoiceOut:
        """ "Gửi trước tiền phòng": bỏ phần điện nước khỏi hóa đơn tháng rồi gửi; lần sau tính gộp."""
        inv = self.repo.get_invoice(hid, invoice_id, for_update=True)
        if inv is None:
            raise not_found("Không tìm thấy hóa đơn")
        if inv.status != "draft" or inv.kind != "monthly":
            raise AppError(409, "Chỉ gửi trước được hóa đơn tháng còn Nháp")
        period = self.repo.get_period_by_id(hid, inv.period_id)
        tenancy = self._tenancy(hid, inv.tenancy_id)
        room = self.repo.get_room(hid, inv.room_id)
        ctx = self._context(hid, period, {room.id: tenancy.people_count})
        vehicles = self.repo.vehicles_of(hid, [tenancy.id])
        used = self._previous_period(hid, period)
        full = self._monthly_built(hid, ctx, room, tenancy, vehicles, period, used, inv.id)
        rent = self._monthly_built(hid, ctx, room, tenancy, vehicles, period, used, inv.id, with_meters=False)
        if full.warnings == rent.warnings:
            raise AppError(409, "Phòng đã đủ chỉ số, hãy gửi hóa đơn như thường")
        if rent.warnings:
            raise AppError(409, "Chưa gửi được: " + "; ".join(rent.warnings))
        if not rent.lines:
            raise AppError(409, "Không có tiền phòng hay phí nào để gửi trước")
        self._save_draft(hid, inv, rent, self.repo.get_household(hid).rounding)
        inv.meter_deferred = True
        self._send(hid, user_id, inv, datetime.now(UTC))
        self.repo.add_audit_log(
            hid, user_id, "send_rent_only", "invoices", inv.id, after={"reason": (data.reason or "").strip() or None}
        )
        self.repo.commit()
        return self._outs(hid, [inv], today)[0]

    # --- điểm nối cho tính năng khác ---
    def get_outstanding_by_tenancy(self, hid: int, tenancy_id: int) -> int:
        """Nợ còn lại của lượt thuê: Σ (tổng − đã trả) các hóa đơn đã gửi chưa trả đủ (gồm bản điều chỉnh)."""
        return sum(
            inv.total - inv.paid_amount
            for inv in self.repo.invoices_of_tenancy(hid, tenancy_id)
            if inv.status in ("sent", "partially_paid")
        )

    def utility_variance(self, hid: int, year: int, month: int) -> UtilityVarianceOut | None:
        """BR-21: chênh lệch của hóa đơn điện lực chung so với tiền điện đã lập trên hóa đơn phòng của kỳ."""
        period = self.get_or_create_period(hid, year, month)
        bill = self.repo.get_utility_bill(hid, period.id, None)
        if bill is None:
            self.repo.commit()
            return None
        invoices = [i for i in self.repo.invoices_of_period(hid, period.id) if i.kind in ("monthly", "final")]
        collected = sum(
            ln.amount
            for ln in self.repo.lines_of(hid, [i.id for i in invoices])
            if ln.meta and ln.meta.get("meter_type") == "electric"
        )
        self.repo.commit()
        return UtilityVarianceOut(
            bill_total=bill.total_amount,
            collected_from_rooms=collected,
            variance=calc.electricity_difference(bill.total_amount, collected),
        )


ONE = timedelta(days=1)
CLEANING_LABEL = "Phí vệ sinh trả phòng"
DEPOSIT_LABEL = "Tiền cọc"


def price_rows_by_template(rows) -> dict[int, list[PriceRow]]:
    out: dict[int, list[PriceRow]] = {}
    for r in rows:
        out.setdefault(r.fee_template_id, []).append(
            PriceRow(r.unit_price, r.effective_from, r.building_id, r.floor_id, r.room_id)
        )
    return out
