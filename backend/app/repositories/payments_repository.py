"""Thu tiền (F08, FR-ROOM-06) và dữ liệu cho bảng thu của kỳ (FR-ROOM-01). Mọi truy vấn lọc theo household_id."""

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.models import Building, Floor, Invoice, Payment, User
from app.repositories.base import BaseRepository


class PaymentsRepository(BaseRepository):
    def get_invoice(self, hid: int, invoice_id: int, for_update: bool = False) -> Invoice | None:
        stmt = select(Invoice).where(Invoice.household_id == hid, Invoice.id == invoice_id)
        if for_update:
            stmt = stmt.with_for_update()
        return self.db.scalars(stmt).first()

    def get_payment(self, hid: int, payment_id: int) -> Payment | None:
        return self.db.scalars(select(Payment).where(Payment.household_id == hid, Payment.id == payment_id)).first()

    def by_idempotency_key(self, hid: int, key: str) -> Payment | None:
        stmt = select(Payment).where(Payment.household_id == hid, Payment.idempotency_key == key)
        return self.db.scalars(stmt).first()

    def payments_of(self, hid: int, invoice_id: int) -> list[Payment]:
        stmt = select(Payment).where(Payment.household_id == hid, Payment.invoice_id == invoice_id)
        return list(self.db.scalars(stmt.order_by(Payment.paid_on, Payment.id)))

    def add_payment(self, hid: int, **fields) -> Payment:
        """Ghi lần thu; trùng mã chống trùng (hai yêu cầu gửi cùng lúc) thì trả None để service đọc lại bản đã có."""
        payment = Payment(household_id=hid, **fields)
        try:
            with self.db.begin_nested():
                self.db.add(payment)
                self.db.flush()
        except IntegrityError:
            return None
        return payment

    def user_names(self, user_ids: set[int]) -> dict[int, str]:
        if not user_ids:
            return {}
        rows = self.db.execute(select(User.id, User.display_name).where(User.id.in_(user_ids)))
        return {uid: name for uid, name in rows}

    def floors(self, hid: int) -> list[Floor]:
        return list(self.db.scalars(select(Floor).where(Floor.household_id == hid)))

    def buildings(self, hid: int) -> list[Building]:
        return list(self.db.scalars(select(Building).where(Building.household_id == hid)))
