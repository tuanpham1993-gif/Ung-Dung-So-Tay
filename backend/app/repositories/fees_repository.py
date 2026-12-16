"""Truy vấn bảng phí: khoản phí, giá theo cấp và lịch sử giá, bật/tắt theo phòng.

Yêu cầu: FR-SET-03, 04, 08, BR-02, BR-17. Phụ trách: Tuấn.
Mọi truy vấn PHẢI lọc theo household_id của người gọi.
"""

from datetime import date

from sqlalchemy import delete, select

from app.models import FeePriceHistory, FeeTemplate, RoomFee
from app.repositories.base import BaseRepository


class FeesRepository(BaseRepository):
    def list_templates(self, hid: int, include_inactive: bool = False) -> list[FeeTemplate]:
        stmt = select(FeeTemplate).where(FeeTemplate.household_id == hid)
        if not include_inactive:
            stmt = stmt.where(FeeTemplate.active.is_(True))
        return list(self.db.scalars(stmt.order_by(FeeTemplate.sort_order, FeeTemplate.id)))

    def get_template(self, hid: int, template_id: int) -> FeeTemplate | None:
        return self.db.scalars(
            select(FeeTemplate).where(FeeTemplate.household_id == hid, FeeTemplate.id == template_id)
        ).first()

    def template_name_taken(self, hid: int, name: str, except_id: int | None = None) -> bool:
        stmt = select(FeeTemplate.id).where(FeeTemplate.household_id == hid, FeeTemplate.name == name)
        if except_id is not None:
            stmt = stmt.where(FeeTemplate.id != except_id)
        return self.db.scalars(stmt).first() is not None

    def rent_template_exists(self, hid: int) -> bool:
        return (
            self.db.scalars(
                select(FeeTemplate.id).where(FeeTemplate.household_id == hid, FeeTemplate.is_rent.is_(True))
            ).first()
            is not None
        )

    def add_template(self, hid: int, **fields) -> FeeTemplate:
        order = len(self.list_templates(hid, include_inactive=True))
        obj = FeeTemplate(household_id=hid, sort_order=order, **fields)
        self.db.add(obj)
        self.db.flush()
        return obj

    # --- lịch sử giá ---
    def list_prices(self, hid: int, template_id: int | None = None) -> list[FeePriceHistory]:
        stmt = select(FeePriceHistory).where(FeePriceHistory.household_id == hid)
        if template_id is not None:
            stmt = stmt.where(FeePriceHistory.fee_template_id == template_id)
        return list(self.db.scalars(stmt.order_by(FeePriceHistory.effective_from.desc(), FeePriceHistory.id.desc())))

    def get_price(self, hid: int, template_id: int, price_id: int) -> FeePriceHistory | None:
        return self.db.scalars(
            select(FeePriceHistory).where(
                FeePriceHistory.household_id == hid,
                FeePriceHistory.fee_template_id == template_id,
                FeePriceHistory.id == price_id,
            )
        ).first()

    def upsert_price(
        self,
        hid: int,
        template_id: int,
        unit_price: int,
        effective_from: date,
        *,
        building_id: int | None = None,
        floor_id: int | None = None,
        room_id: int | None = None,
    ) -> tuple[FeePriceHistory, int | None]:
        """Ghi giá cho một đích từ kỳ effective_from. Trả (bản ghi, giá cũ cùng kỳ nếu có)."""
        existing = self.db.scalars(
            select(FeePriceHistory).where(
                FeePriceHistory.household_id == hid,
                FeePriceHistory.fee_template_id == template_id,
                FeePriceHistory.effective_from == effective_from,
                FeePriceHistory.building_id.is_(building_id)
                if building_id is None
                else FeePriceHistory.building_id == building_id,
                FeePriceHistory.floor_id.is_(floor_id) if floor_id is None else FeePriceHistory.floor_id == floor_id,
                FeePriceHistory.room_id.is_(room_id) if room_id is None else FeePriceHistory.room_id == room_id,
            )
        ).first()
        if existing is not None:
            old = existing.unit_price
            existing.unit_price = unit_price
            return existing, old
        row = FeePriceHistory(
            household_id=hid,
            fee_template_id=template_id,
            unit_price=unit_price,
            effective_from=effective_from,
            building_id=building_id,
            floor_id=floor_id,
            room_id=room_id,
        )
        self.db.add(row)
        self.db.flush()
        return row, None

    # --- bật/tắt theo phòng ---
    def list_room_fees(self, hid: int, template_id: int | None = None, room_id: int | None = None) -> list[RoomFee]:
        stmt = select(RoomFee).where(RoomFee.household_id == hid)
        if template_id is not None:
            stmt = stmt.where(RoomFee.fee_template_id == template_id)
        if room_id is not None:
            stmt = stmt.where(RoomFee.room_id == room_id)
        return list(self.db.scalars(stmt))

    def set_room_fee(self, hid: int, template_id: int, room_id: int, enabled: bool | None) -> None:
        existing = self.db.scalars(
            select(RoomFee).where(
                RoomFee.household_id == hid, RoomFee.fee_template_id == template_id, RoomFee.room_id == room_id
            )
        ).first()
        if enabled is None:
            if existing is not None:
                self.db.delete(existing)
        elif existing is not None:
            existing.enabled = enabled
        else:
            self.db.add(RoomFee(household_id=hid, fee_template_id=template_id, room_id=room_id, enabled=enabled))
        self.db.flush()

    def delete_price(self, price: FeePriceHistory) -> None:
        self.db.execute(delete(FeePriceHistory).where(FeePriceHistory.id == price.id))
