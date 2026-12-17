"""Kỳ, chỉ số, hóa đơn điện lực, hóa đơn phòng.

Yêu cầu: FR-ROOM-01, 03, 04, 11, BR-01, BR-03, BR-04, BR-08, BR-14, BR-15, BR-21. Phụ trách: Tuấn.
Mọi truy vấn PHẢI lọc theo household_id của người gọi.
"""

from datetime import date

from sqlalchemy import delete, or_, select
from sqlalchemy.exc import IntegrityError

from app.models import (
    BillingPeriod,
    FeePriceHistory,
    FeeTemplate,
    Household,
    Invoice,
    InvoiceLine,
    Meter,
    MeterReading,
    MeterRoom,
    Room,
    RoomFee,
    Tenancy,
    TenancyVehicle,
    UtilityBill,
    VehicleType,
)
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
        stmt = select(MeterReading).where(
            MeterReading.household_id == hid, MeterReading.period_id == period_id, MeterReading.kind == "period_end"
        )
        return list(self.db.scalars(stmt))

    def move_out_readings_of_period(self, hid: int, period_id: int) -> list[MeterReading]:
        stmt = select(MeterReading).where(
            MeterReading.household_id == hid, MeterReading.period_id == period_id, MeterReading.kind == "move_out"
        )
        return list(self.db.scalars(stmt.order_by(MeterReading.read_on, MeterReading.id)))

    def get_move_out_reading(self, hid: int, meter_id: int, tenancy_id: int) -> MeterReading | None:
        stmt = (
            select(MeterReading)
            .where(
                MeterReading.household_id == hid,
                MeterReading.meter_id == meter_id,
                MeterReading.tenancy_id == tenancy_id,
                MeterReading.kind == "move_out",
            )
            .with_for_update()
        )
        return self.db.scalars(stmt).first()

    def get_reading(self, hid: int, meter_id: int, period_id: int, for_update: bool = False) -> MeterReading | None:
        stmt = select(MeterReading).where(
            MeterReading.household_id == hid,
            MeterReading.meter_id == meter_id,
            MeterReading.period_id == period_id,
            MeterReading.kind == "period_end",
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
                MeterReading.kind == "period_end",
                BillingPeriod.start_date < period.start_date,
            )
            .order_by(BillingPeriod.start_date.desc())
        )
        return self.db.scalars(stmt).first()

    def billed_reading_since(
        self, hid: int, meter_id: int, tenancy_id: int, period: BillingPeriod
    ) -> MeterReading | None:
        """Lần chốt mới nhất, từ tháng `period` trở đi, đã nằm trên hóa đơn tháng đã gửi của lượt thuê."""
        stmt = (
            select(MeterReading)
            .join(BillingPeriod, BillingPeriod.id == MeterReading.period_id)
            .join(Invoice, Invoice.period_id == MeterReading.period_id)
            .where(
                MeterReading.household_id == hid,
                MeterReading.meter_id == meter_id,
                MeterReading.kind == "period_end",
                MeterReading.skipped_by_invoice_id.is_(None),
                BillingPeriod.start_date >= period.start_date,
                Invoice.household_id == hid,
                Invoice.tenancy_id == tenancy_id,
                Invoice.kind == "monthly",
                Invoice.status.not_in(("draft", "cancelled")),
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
                MeterReading.kind == "period_end",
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
            Invoice.household_id == hid,
            Invoice.period_id == period_id,
            Invoice.kind == "monthly",
            Invoice.status.not_in(("draft", "cancelled")),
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

    # --- dữ liệu để lập hóa đơn (nạp một lần cho cả kỳ) ---
    def rental_rooms(self, hid: int) -> list[Room]:
        stmt = select(Room).where(Room.household_id == hid, Room.type == "rental")
        return list(self.db.scalars(stmt.order_by(Room.sort_order, Room.id)))

    def all_rooms(self, hid: int) -> list[Room]:
        return list(self.db.scalars(select(Room).where(Room.household_id == hid)))

    def get_room(self, hid: int, room_id: int) -> Room | None:
        return self.db.scalars(select(Room).where(Room.household_id == hid, Room.id == room_id)).first()

    def tenancies_overlapping(self, hid: int, start: date, end_inclusive: date) -> list[Tenancy]:
        """Lượt thuê có ở ít nhất một ngày trong [start, end_inclusive] (ngày trả phòng không tính là ngày ở)."""
        stmt = select(Tenancy).where(
            Tenancy.household_id == hid,
            Tenancy.start_date <= end_inclusive,
            or_(Tenancy.end_date.is_(None), Tenancy.end_date > start),
        )
        return list(self.db.scalars(stmt))

    def get_tenancy(self, hid: int, tenancy_id: int) -> Tenancy | None:
        return self.db.scalars(select(Tenancy).where(Tenancy.household_id == hid, Tenancy.id == tenancy_id)).first()

    def vehicles_of(self, hid: int, tenancy_ids: list[int]) -> list[TenancyVehicle]:
        if not tenancy_ids:
            return []
        stmt = select(TenancyVehicle).where(
            TenancyVehicle.household_id == hid, TenancyVehicle.tenancy_id.in_(tenancy_ids)
        )
        return list(self.db.scalars(stmt))

    def vehicle_types(self, hid: int) -> list[VehicleType]:
        return list(self.db.scalars(select(VehicleType).where(VehicleType.household_id == hid)))

    def fee_templates(self, hid: int) -> list[FeeTemplate]:
        stmt = select(FeeTemplate).where(FeeTemplate.household_id == hid, FeeTemplate.active.is_(True))
        return list(self.db.scalars(stmt.order_by(FeeTemplate.sort_order, FeeTemplate.id)))

    def fee_prices(self, hid: int) -> list[FeePriceHistory]:
        return list(self.db.scalars(select(FeePriceHistory).where(FeePriceHistory.household_id == hid)))

    def room_fees(self, hid: int) -> list[RoomFee]:
        return list(self.db.scalars(select(RoomFee).where(RoomFee.household_id == hid)))

    def meter_rooms(self, hid: int) -> list[MeterRoom]:
        return list(self.db.scalars(select(MeterRoom).where(MeterRoom.household_id == hid)))

    # --- hóa đơn ---
    def get_invoice(self, hid: int, invoice_id: int, for_update: bool = False) -> Invoice | None:
        stmt = select(Invoice).where(Invoice.household_id == hid, Invoice.id == invoice_id)
        if for_update:
            stmt = stmt.with_for_update()
        return self.db.scalars(stmt).first()

    def get_monthly_invoice(self, hid: int, tenancy_id: int, period_id: int) -> Invoice | None:
        stmt = (
            select(Invoice)
            .where(
                Invoice.household_id == hid,
                Invoice.tenancy_id == tenancy_id,
                Invoice.period_id == period_id,
                Invoice.kind == "monthly",
            )
            .with_for_update()
        )
        return self.db.scalars(stmt).first()

    def get_tenancy_invoice(self, hid: int, tenancy_id: int, kind: str) -> Invoice | None:
        stmt = (
            select(Invoice)
            .where(Invoice.household_id == hid, Invoice.tenancy_id == tenancy_id, Invoice.kind == kind)
            .with_for_update()
        )
        return self.db.scalars(stmt).first()

    def invoices_of_period(self, hid: int, period_id: int) -> list[Invoice]:
        stmt = select(Invoice).where(Invoice.household_id == hid, Invoice.period_id == period_id)
        return list(self.db.scalars(stmt.order_by(Invoice.room_id, Invoice.id)))

    def invoices_of_tenancy(self, hid: int, tenancy_id: int) -> list[Invoice]:
        stmt = select(Invoice).where(Invoice.household_id == hid, Invoice.tenancy_id == tenancy_id)
        return list(self.db.scalars(stmt.order_by(Invoice.id)))

    def lines_of(self, hid: int, invoice_ids: list[int]) -> list[InvoiceLine]:
        if not invoice_ids:
            return []
        stmt = select(InvoiceLine).where(InvoiceLine.household_id == hid, InvoiceLine.invoice_id.in_(invoice_ids))
        return list(self.db.scalars(stmt.order_by(InvoiceLine.invoice_id, InvoiceLine.sort_order, InvoiceLine.id)))

    def add_invoice(self, hid: int, **fields) -> Invoice:
        obj = Invoice(household_id=hid, **fields)
        self.db.add(obj)
        self.db.flush()
        return obj

    def replace_lines(self, hid: int, invoice: Invoice, lines: list[dict]) -> None:
        """Chỉ dùng cho hóa đơn Nháp: hóa đơn đã gửi không sửa (BR-03)."""
        assert invoice.status == "draft"
        self.db.execute(
            delete(InvoiceLine).where(InvoiceLine.household_id == hid, InvoiceLine.invoice_id == invoice.id)
        )
        for fields in lines:
            self.db.add(InvoiceLine(household_id=hid, invoice_id=invoice.id, **fields))
        self.db.flush()
