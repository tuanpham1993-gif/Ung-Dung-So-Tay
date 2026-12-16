"""Kỳ, chỉ số, hóa đơn điện lực, hóa đơn phòng.

Yêu cầu: FR-ROOM-01, 03, 04, 11, BR-01, BR-03, BR-04, BR-08, BR-14, BR-15, BR-21. Phụ trách: Tuấn.
Mọi truy vấn PHẢI lọc theo household_id của người gọi.
"""

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.models import BillingPeriod, Household, Invoice, Meter, MeterReading, UtilityBill
from app.repositories.base import BaseRepository


class BillingRepository(BaseRepository):
    # --- kỳ ---
    def get_household(self, hid: int) -> Household | None:
        return self.db.get(Household, hid)

    def get_period(self, hid: int, year: int, month: int) -> BillingPeriod | None:
        stmt = select(BillingPeriod).where(
            BillingPeriod.household_id == hid, BillingPeriod.year == year, BillingPeriod.month == month
        )
        return self.db.scalars(stmt).first()

    def add_period(self, hid: int, **fields) -> BillingPeriod:
        """Tạo kỳ; hai yêu cầu cùng tạo một kỳ thì yêu cầu sau lấy lại kỳ đã có (khóa duy nhất)."""
        try:
            with self.db.begin_nested():
                obj = BillingPeriod(household_id=hid, **fields)
                self.db.add(obj)
                self.db.flush()
            return obj
        except IntegrityError:
            existing = self.get_period(hid, fields["year"], fields["month"])
            if existing is None:
                raise
            return existing

    # --- đồng hồ, chỉ số ---
    def list_active_meters(self, hid: int) -> list[Meter]:
        stmt = select(Meter).where(Meter.household_id == hid, Meter.active.is_(True))
        return list(self.db.scalars(stmt.order_by(Meter.meter_type, Meter.id)))

    def get_meter(self, hid: int, meter_id: int) -> Meter | None:
        return self.db.scalars(select(Meter).where(Meter.household_id == hid, Meter.id == meter_id)).first()

    def readings_of_period(self, hid: int, period_id: int) -> list[MeterReading]:
        stmt = select(MeterReading).where(MeterReading.household_id == hid, MeterReading.period_id == period_id)
        return list(self.db.scalars(stmt))

    def get_reading(self, hid: int, meter_id: int, period_id: int, for_update: bool = False) -> MeterReading | None:
        stmt = select(MeterReading).where(
            MeterReading.household_id == hid, MeterReading.meter_id == meter_id, MeterReading.period_id == period_id
        )
        if for_update:
            stmt = stmt.with_for_update()
        return self.db.scalars(stmt).first()

    def last_reading_before(self, hid: int, meter_id: int, period: BillingPeriod) -> MeterReading | None:
        """Chỉ số gần nhất của đồng hồ ở các kỳ trước kỳ đang xét."""
        stmt = (
            select(MeterReading)
            .join(BillingPeriod, BillingPeriod.id == MeterReading.period_id)
            .where(
                MeterReading.household_id == hid,
                MeterReading.meter_id == meter_id,
                BillingPeriod.start_date < period.start_date,
            )
            .order_by(BillingPeriod.start_date.desc())
        )
        return self.db.scalars(stmt).first()

    def has_reading_after(self, hid: int, meter_id: int, period: BillingPeriod) -> bool:
        stmt = (
            select(MeterReading.id)
            .join(BillingPeriod, BillingPeriod.id == MeterReading.period_id)
            .where(
                MeterReading.household_id == hid,
                MeterReading.meter_id == meter_id,
                BillingPeriod.start_date > period.start_date,
            )
        )
        return self.db.scalars(stmt).first() is not None

    def add_reading(self, hid: int, **fields) -> MeterReading:
        obj = MeterReading(household_id=hid, **fields)
        self.db.add(obj)
        self.db.flush()
        return obj

    def period_has_sent_invoice(self, hid: int, period_id: int) -> bool:
        stmt = select(Invoice.id).where(
            Invoice.household_id == hid, Invoice.period_id == period_id, Invoice.status != "draft"
        )
        return self.db.scalars(stmt).first() is not None

    # --- hóa đơn điện lực ---
    def get_utility_bill(
        self, hid: int, period_id: int, meter_id: int | None, for_update: bool = False
    ) -> UtilityBill | None:
        stmt = select(UtilityBill).where(UtilityBill.household_id == hid, UtilityBill.period_id == period_id)
        stmt = stmt.where(UtilityBill.meter_id.is_(None) if meter_id is None else UtilityBill.meter_id == meter_id)
        if for_update:
            stmt = stmt.with_for_update()
        return self.db.scalars(stmt).first()

    def utility_bills_of_period(self, hid: int, period_id: int) -> list[UtilityBill]:
        stmt = select(UtilityBill).where(UtilityBill.household_id == hid, UtilityBill.period_id == period_id)
        return list(self.db.scalars(stmt.order_by(UtilityBill.id)))

    def add_utility_bill(self, hid: int, **fields) -> UtilityBill:
        obj = UtilityBill(household_id=hid, **fields)
        self.db.add(obj)
        self.db.flush()
        return obj
