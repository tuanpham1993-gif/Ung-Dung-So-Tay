"""Thu tiền mặt / chuyển khoản tự xác nhận (F08, FR-ROOM-06, NFR-07) và bảng thu của kỳ (F07, FR-ROOM-01).

VietQR và webhook ngân hàng (FR-ROOM-05, 07) làm sau.
"""

from datetime import UTC, date, datetime

from app.core.errors import AppError, not_found
from app.models import Invoice, Payment
from app.repositories.payments_repository import PaymentsRepository
from app.schemas.payments import (
    CollectionGroup,
    CollectionInvoice,
    CollectionOut,
    CollectionRoom,
    CollectionTenant,
    PaymentIn,
    PaymentOut,
    PaymentResult,
    VoidIn,
)
from app.services import collection as col
from app.services.billing_service import BillingService

KIND_ORDER = {"move_in": 0, "monthly": 1, "final": 2, "adjustment": 3}


class PaymentsService:
    def __init__(self, repo: PaymentsRepository, billing: BillingService):
        self.repo = repo
        self.billing = billing

    # --- ghi lần thu ---
    def record(self, hid: int, user_id: int, invoice_id: int, data: PaymentIn, today: date) -> PaymentResult:
        inv = self.repo.get_invoice(hid, invoice_id, for_update=True)
        if inv is None:
            raise not_found("Không tìm thấy hóa đơn")
        if data.idempotency_key:
            done = self.repo.by_idempotency_key(hid, data.idempotency_key)
            if done is not None:  # bấm 2 lần hoặc gửi lại khi mạng lỗi: trả lại kết quả lần đầu
                if done.invoice_id != inv.id:
                    raise AppError(409, "Mã chống trùng đã dùng cho hóa đơn khác")
                return self._result(hid, done, inv, today)
        if inv.status == "cancelled":
            raise AppError(409, "Hóa đơn đã hủy")
        if inv.status == "draft":
            raise AppError(409, "Hóa đơn còn Nháp: gửi hóa đơn trước rồi mới thu")
        left = col.remaining(inv.total, inv.paid_amount)
        amount = left if data.amount is None else data.amount
        problem = col.check_amount(inv.total, inv.paid_amount, amount)
        if problem:
            raise AppError(409 if left == 0 else 422, problem)
        paid_on = data.paid_on or today
        if paid_on > today:
            raise AppError(422, "Ngày thu không được sau hôm nay")
        note = " ".join(data.note.split()) if data.note else None
        payment = self.repo.add_payment(
            hid,
            invoice_id=inv.id,
            amount=amount,
            method=data.method,
            paid_on=paid_on,
            received_by=user_id,
            note=note or None,
            idempotency_key=data.idempotency_key,
        )
        if payment is None:  # yêu cầu cùng mã vừa ghi xong ở phiên khác
            done = self.repo.by_idempotency_key(hid, data.idempotency_key)
            return self._result(hid, done, inv, today)
        before = {"status": inv.status, "paid_amount": inv.paid_amount}
        self._apply(inv)
        self.repo.add_audit_log(
            hid,
            user_id,
            "record_payment",
            "invoices",
            inv.id,
            before=before,
            after={
                "payment_id": payment.id,
                "amount": amount,
                "method": data.method,
                "paid_on": paid_on.isoformat(),
                "status": inv.status,
                "paid_amount": inv.paid_amount,
            },
        )
        self.repo.commit()
        return self._result(hid, payment, inv, today)

    def void(self, hid: int, user_id: int, payment_id: int, data: VoidIn, today: date) -> PaymentResult:
        payment = self.repo.get_payment(hid, payment_id)
        if payment is None:
            raise not_found("Không tìm thấy lần thu")
        inv = self.repo.get_invoice(hid, payment.invoice_id, for_update=True)
        self.repo.db.refresh(payment)  # đọc lại sau khi khóa hóa đơn: hai người cùng hủy thì người sau thấy đã hủy
        if payment.voided_at is not None:
            raise AppError(409, "Lần thu này đã hủy rồi")
        before = {"status": inv.status, "paid_amount": inv.paid_amount}
        payment.voided_at = datetime.now(UTC)
        payment.voided_by = user_id
        payment.void_reason = data.reason
        self.repo.db.flush()
        self._apply(inv)
        self.repo.add_audit_log(
            hid,
            user_id,
            "void_payment",
            "invoices",
            inv.id,
            before=before,
            after={
                "payment_id": payment.id,
                "amount": payment.amount,
                "reason": data.reason,
                "status": inv.status,
                "paid_amount": inv.paid_amount,
            },
        )
        self.repo.commit()
        return self._result(hid, payment, inv, today)

    def list_payments(self, hid: int, invoice_id: int) -> list[PaymentOut]:
        if self.repo.get_invoice(hid, invoice_id) is None:
            raise not_found("Không tìm thấy hóa đơn")
        payments = self.repo.payments_of(hid, invoice_id)
        names = self.repo.user_names({p.received_by for p in payments} | {p.voided_by for p in payments if p.voided_by})
        return [self._out(p, names) for p in payments]

    def _apply(self, inv: Invoice) -> None:
        """Tính lại số đã trả và trạng thái từ các lần thu còn hiệu lực (không cộng dồn để không lệch)."""
        paid = sum(p.amount for p in self.repo.payments_of(inv.household_id, inv.id) if p.voided_at is None)
        inv.paid_amount = paid
        inv.status = col.paid_state(inv.total, paid)

    def _result(self, hid: int, payment: Payment, inv: Invoice, today: date) -> PaymentResult:
        names = self.repo.user_names({payment.received_by} | ({payment.voided_by} if payment.voided_by else set()))
        invoice = self.billing.get_invoice(hid, inv.id, today)
        return PaymentResult(payment=self._out(payment, names), invoice=invoice)

    @staticmethod
    def _out(p: Payment, names: dict[int, str]) -> PaymentOut:
        return PaymentOut(
            id=p.id,
            invoice_id=p.invoice_id,
            amount=p.amount,
            method=p.method,
            paid_on=p.paid_on,
            received_by_name=names.get(p.received_by, ""),
            note=p.note,
            created_at=p.created_at.isoformat() if p.created_at else "",
            voided=p.voided_at is not None,
            void_reason=p.void_reason,
            voided_by_name=names.get(p.voided_by) if p.voided_by else None,
        )

    # --- bảng thu của kỳ (FR-ROOM-01) ---
    def collection(self, hid: int, year: int, month: int, today: date) -> CollectionOut:
        period = self.billing.get_or_create_period(hid, year, month)
        brepo = self.billing.repo
        invoices = brepo.invoices_of_period(hid, period.id)
        tenancies = {t.id: t for t in brepo.tenancies_overlapping(hid, period.start_date, period.end_date)}
        for inv in invoices:  # người đã dọn đi nhưng còn hóa đơn trong kỳ
            if inv.tenancy_id not in tenancies:
                t = brepo.get_tenancy(hid, inv.tenancy_id)
                if t is not None:
                    tenancies[t.id] = t
        by_tenancy: dict[int, list[Invoice]] = {}
        for inv in invoices:
            by_tenancy.setdefault(inv.tenancy_id, []).append(inv)

        rooms = sorted(brepo.all_rooms(hid), key=lambda r: (r.sort_order, r.id))
        floors = {f.id: f for f in self.repo.floors(hid)}
        buildings = {b.id: b for b in self.repo.buildings(hid)}
        many_buildings = len(buildings) > 1

        groups: dict[tuple, CollectionGroup] = {}
        total_billed = total_paid = 0
        for room in rooms:
            tenants = []
            for t in sorted((t for t in tenancies.values() if t.room_id == room.id), key=lambda t: t.start_date):
                invs = sorted(by_tenancy.get(t.id, []), key=lambda i: (KIND_ORDER.get(i.kind, 9), i.id))
                figs = col.tenancy_figures(
                    [col.InvoiceFigures(i.status, i.total, i.paid_amount, i.due_date) for i in invs], today
                )
                total_billed += figs.billed
                total_paid += figs.paid
                tenants.append(
                    CollectionTenant(
                        tenancy_id=t.id,
                        tenant_name=t.display_name,
                        moved_out=t.end_date is not None and t.end_date <= today,
                        status=figs.status,
                        billed=figs.billed,
                        paid=figs.paid,
                        owed=figs.owed,
                        invoices=[self._col_invoice(i, today) for i in invs],
                    )
                )
            if room.type == "inactive" and not tenants:
                continue
            floor = floors.get(room.floor_id) if room.floor_id else None
            building = buildings.get(room.building_id) if room.building_id else None
            key = (
                building.sort_order if building else -1,
                building.id if building else 0,
                floor.sort_order if floor else -1,
                floor.id if floor else 0,
            )
            if key not in groups:
                parts = []
                if building and many_buildings:
                    parts.append(building.name)
                if floor:
                    parts.append(floor.name)
                elif building and not many_buildings:
                    parts.append(building.name)
                groups[key] = CollectionGroup(name=" · ".join(parts) or "Phòng", rooms=[])
            groups[key].rooms.append(
                CollectionRoom(room_id=room.id, room_code=room.code, room_type=room.type, tenants=tenants)
            )
        self.repo.commit()  # kỳ có thể vừa được tạo
        return CollectionOut(
            period_id=period.id,
            start_date=period.start_date,
            end_date=period.end_date,
            billed=total_billed,
            paid=total_paid,
            owed=total_billed - total_paid,
            groups=[groups[k] for k in sorted(groups)],
        )

    @staticmethod
    def _col_invoice(i: Invoice, today: date) -> CollectionInvoice:
        overdue = col.is_overdue(col.InvoiceFigures(i.status, i.total, i.paid_amount, i.due_date), today)
        return CollectionInvoice(
            id=i.id,
            kind=i.kind,
            status=i.status,
            display_status="overdue" if overdue else i.status,
            total=i.total,
            paid_amount=i.paid_amount,
            remaining=col.remaining(i.total, i.paid_amount),
            due_date=i.due_date,
        )
