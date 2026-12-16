"""Người thuê, lượt thuê, xe, trả phòng, hoàn cọc.

Yêu cầu: FR-ROOM-02, FR-ROOM-09, BR-06, BR-08, BR-16, BR-20, BR-22. Phụ trách: Tuấn.
Có: vào ở, sửa thông tin/xe, báo trả phòng, đề xuất hoàn cọc, chốt trả phòng (du di, khóa tài khoản).
Chốt trả phòng lập và gửi hóa đơn cuối kỳ (F07) trong cùng transaction, rồi tính tiền hoàn (BR-06).
"""

from datetime import date

from app.core.errors import AppError, not_found
from app.models import Tenancy
from app.repositories.households_repository import HouseholdsRepository
from app.repositories.tenancies_repository import TenanciesRepository
from app.schemas.billing import FinalInvoiceIn
from app.schemas.tenancies import (
    MoveOutIn,
    MoveOutNoticeIn,
    MoveOutResult,
    RefundProposalOut,
    TenancyIn,
    TenancyOut,
    TenancyUpdate,
    TenancyVehicleIn,
    TenancyVehicleOut,
)
from app.services import billing_calculator as calc


class TenanciesService:
    def __init__(self, tenancies: TenanciesRepository, houses: HouseholdsRepository, billing=None):
        self.tenancies = tenancies
        self.houses = houses
        self.billing = billing  # BillingService dùng chung phiên DB; cần cho chốt trả phòng

    # --- điểm nối cho hóa đơn (Lợi) ---
    def get_active_tenancy(self, hid: int, room_id: int) -> Tenancy | None:
        return self.tenancies.get_active_by_room(hid, room_id)

    def get_tenancy_for_period(self, hid: int, room_id: int, period_start: date, period_end: date) -> Tenancy | None:
        return self.tenancies.get_for_period(hid, room_id, period_start, period_end)

    # --- đọc ---
    def _out(self, tenancy: Tenancy, vehicles) -> TenancyOut:
        out = TenancyOut.model_validate(tenancy)
        out.vehicles = [TenancyVehicleOut.model_validate(v) for v in vehicles if v.tenancy_id == tenancy.id]
        return out

    def _tenancy(self, hid: int, tenancy_id: int) -> Tenancy:
        tenancy = self.tenancies.get(hid, tenancy_id)
        if tenancy is None:
            raise not_found("Không tìm thấy lượt thuê")
        return tenancy

    def list_active(self, hid: int) -> list[TenancyOut]:
        items = self.tenancies.list_active(hid)
        vehicles = self.tenancies.list_vehicles(hid, [t.id for t in items])
        return [self._out(t, vehicles) for t in items]

    def get(self, hid: int, tenancy_id: int) -> TenancyOut:
        tenancy = self._tenancy(hid, tenancy_id)
        return self._out(tenancy, self.tenancies.list_vehicles(hid, [tenancy.id]))

    # --- vào ở ---
    def _check_vehicle_types(self, hid: int, items: list[TenancyVehicleIn]) -> None:
        wanted = {i.vehicle_type_id for i in items}
        found = {v.id: v for v in self.tenancies.vehicle_types_by_ids(hid, list(wanted))}
        if wanted - found.keys():
            raise not_found("Không tìm thấy loại xe")
        if any(not found[i].active for i in wanted):
            raise AppError(400, "Loại xe đã ngưng dùng, hãy chọn loại khác")

    def _check_people(self, hid: int, room, people_count: int) -> None:
        """Số người không vượt số người tối đa của loại phòng (vd Phòng nhỏ tối đa 2 người)."""
        if room is None or room.category_id is None:
            return
        cat = self.houses.get_room_category(hid, room.category_id)
        if cat is not None and cat.max_people is not None and people_count > cat.max_people:
            raise AppError(422, f"{cat.name} ở tối đa {cat.max_people} người")

    def check_in(self, hid: int, user_id: int, data: TenancyIn) -> TenancyOut:
        room = self.houses.get_room(hid, data.room_id)
        if room is None:
            raise not_found("Không tìm thấy phòng")
        if room.type != "rental":  # BR-08: chỉ phòng cho thuê mới có lượt thuê
            raise AppError(400, "Chỉ phòng cho thuê mới nhận người thuê")
        if self.tenancies.get_active_by_room(hid, room.id) is not None:
            raise AppError(409, f"Phòng {room.code} đang có người ở")
        self._check_vehicle_types(hid, data.vehicles)
        self._check_people(hid, room, data.people_count)
        tenancy = self.tenancies.add(
            hid,
            room_id=room.id,
            display_name=data.display_name.strip(),
            phone=(data.phone or "").strip() or None,
            people_count=data.people_count,
            start_date=data.start_date,
            deposit=data.deposit,
        )
        for v in data.vehicles:
            self.tenancies.add_vehicle(
                hid,
                tenancy_id=tenancy.id,
                vehicle_type_id=v.vehicle_type_id,
                plate=(v.plate or "").strip() or None,
                start_date=data.start_date,
            )
        self.tenancies.add_audit_log(
            hid,
            user_id,
            "check_in",
            "tenancies",
            tenancy.id,
            after={"room_id": room.id, "start_date": data.start_date.isoformat(), "deposit": data.deposit},
        )
        self.tenancies.commit()
        return self.get(hid, tenancy.id)

    # --- sửa ---
    def _require_open(self, tenancy: Tenancy) -> None:
        if tenancy.end_date is not None:
            raise AppError(400, "Lượt thuê này đã kết thúc")

    def update(self, hid: int, user_id: int, tenancy_id: int, data: TenancyUpdate) -> TenancyOut:
        tenancy = self._tenancy(hid, tenancy_id)
        self._require_open(tenancy)
        changes = data.model_dump(exclude_unset=True)
        if changes.get("display_name") is None:
            changes.pop("display_name", None)
        if changes.get("people_count") is None:
            changes.pop("people_count", None)
        if changes.get("deposit") is None:
            changes.pop("deposit", None)
        if "people_count" in changes:
            self._check_people(hid, self.houses.get_room(hid, tenancy.room_id), changes["people_count"])
        if "display_name" in changes:
            changes["display_name"] = changes["display_name"].strip()
        if "phone" in changes:
            changes["phone"] = (changes["phone"] or "").strip() or None
        before = {k: getattr(tenancy, k) for k in changes}
        for key, value in changes.items():
            setattr(tenancy, key, value)
        if changes:
            self.tenancies.add_audit_log(
                hid, user_id, "update_tenancy", "tenancies", tenancy.id, before=before, after=changes
            )
        self.tenancies.commit()
        return self.get(hid, tenancy.id)

    def add_vehicle(self, hid: int, user_id: int, tenancy_id: int, data: TenancyVehicleIn, today: date) -> TenancyOut:
        tenancy = self._tenancy(hid, tenancy_id)
        self._require_open(tenancy)
        self._check_vehicle_types(hid, [data])
        self.tenancies.add_vehicle(
            hid,
            tenancy_id=tenancy.id,
            vehicle_type_id=data.vehicle_type_id,
            plate=(data.plate or "").strip() or None,
            start_date=max(today, tenancy.start_date),
        )
        self.tenancies.add_audit_log(
            hid, user_id, "add_vehicle", "tenancies", tenancy.id, after={"vehicle_type_id": data.vehicle_type_id}
        )
        self.tenancies.commit()
        return self.get(hid, tenancy.id)

    def remove_vehicle(self, hid: int, user_id: int, tenancy_id: int, vehicle_id: int, today: date) -> TenancyOut:
        """Không xóa cứng: đặt ngày kết thúc để giữ lịch sử (hóa đơn kỳ trước vẫn đúng)."""
        tenancy = self._tenancy(hid, tenancy_id)
        self._require_open(tenancy)
        vehicle = self.tenancies.get_vehicle(hid, tenancy_id, vehicle_id)
        if vehicle is None:
            raise not_found("Không tìm thấy xe")
        vehicle.end_date = max(today, vehicle.start_date)
        self.tenancies.add_audit_log(
            hid, user_id, "remove_vehicle", "tenancies", tenancy.id, before={"vehicle_id": vehicle_id}
        )
        self.tenancies.commit()
        return self.get(hid, tenancy.id)

    # --- trả phòng, hoàn cọc (FR-ROOM-09, FR-AUTH-05, BR-20, BR-22) ---
    def record_notice(self, hid: int, user_id: int, tenancy_id: int, data: MoveOutNoticeIn, today: date) -> TenancyOut:
        """Ghi ngày người thuê báo trả phòng. Ghi lại được nếu chủ nhà nhập nhầm; mỗi lần đều có audit log."""
        tenancy = self._tenancy(hid, tenancy_id)
        if tenancy.end_date is not None:
            raise AppError(409, "Lượt thuê này đã trả phòng")
        if data.notice_date < tenancy.start_date:
            raise AppError(422, "Ngày báo trả phòng không được trước ngày vào ở")
        if data.notice_date > today:
            raise AppError(422, "Ngày báo trả phòng không được sau hôm nay")
        before = {"notice_date": tenancy.notice_date.isoformat() if tenancy.notice_date else None}
        tenancy.notice_date = data.notice_date
        self.tenancies.add_audit_log(
            hid,
            user_id,
            "move_out_notice",
            "tenancies",
            tenancy.id,
            before=before,
            after={"notice_date": data.notice_date.isoformat()},
        )
        self.tenancies.commit()
        return self.get(hid, tenancy.id)

    def _proposal(self, hid: int, tenancy: Tenancy, end_date: date) -> RefundProposalOut:
        if tenancy.notice_date is None:
            raise AppError(409, "Hãy ghi ngày người thuê báo trả phòng trước")
        if end_date < tenancy.notice_date:
            raise AppError(422, "Ngày trả phòng không được trước ngày báo trả phòng")
        house = self.houses.get_household(hid)
        if house is None or house.refund_notice_days is None or house.refund_min_stay_months is None:
            raise AppError(409, "Hộ chưa cài điều kiện hoàn cọc (số ngày báo trước, số tháng ở tối thiểu)")
        days = calc.notice_days(tenancy.notice_date, end_date)
        months = calc.months_stayed(tenancy.start_date, end_date)
        reasons = []
        notice_ok = days >= house.refund_notice_days
        months_ok = months >= house.refund_min_stay_months
        if not notice_ok:
            reasons.append(f"Báo trước {days} ngày, cần ít nhất {house.refund_notice_days} ngày")
        if not months_ok:
            reasons.append(f"Ở {months} tháng, cần ít nhất {house.refund_min_stay_months} tháng")
        penalty = 0
        if notice_ok and months_ok:
            outcome = "full"
        elif months_ok and house.no_notice_penalty_percent is not None:
            outcome = "late_notice"
            penalty = calc.deposit_penalty(tenancy.deposit, house.no_notice_penalty_percent)
        else:
            outcome = "forfeit"
            penalty = tenancy.deposit
        return RefundProposalOut(
            eligible=not reasons,
            outcome=outcome,
            penalty=penalty,
            justified_fee=house.justified_exit_fee or 0,
            reasons=reasons,
            notice_date=tenancy.notice_date,
            end_date=end_date,
            notice_days=days,
            months_stayed=months,
            min_notice_days=house.refund_notice_days,
            min_stay_months=house.refund_min_stay_months,
            deposit=tenancy.deposit,
        )

    def refund_proposal(self, hid: int, tenancy_id: int, end_date: date) -> RefundProposalOut:
        """BR-20: app tự đề xuất hoàn hay không hoàn cọc; chủ nhà xác nhận khi chốt trả phòng."""
        tenancy = self._tenancy(hid, tenancy_id)
        if tenancy.end_date is not None:
            raise AppError(409, "Lượt thuê này đã trả phòng")
        return self._proposal(hid, tenancy, end_date)

    def move_out(self, hid: int, user_id: int, tenancy_id: int, data: MoveOutIn, today: date) -> MoveOutResult:
        """Chốt trả phòng (tất toán), một transaction:
        1. lập và gửi hóa đơn cuối kỳ với chỉ số ngày trả phòng (F07);
        2. ghi quyết định hoàn cọc theo đề xuất hoặc du di (BR-20, BR-22);
        3. tiền trả lại = cọc − phần cọc bị trừ (báo trễ) hoặc phí khi có lý do − hư hỏng − hóa đơn cuối kỳ (BR-06);
           mất cọc thì nhà giữ cọc, hóa đơn cuối kỳ thu riêng, không trả lại ngày đã thu trước mà chưa ở;
        4. kết thúc xe, khóa tài khoản người thuê (FR-AUTH-05).

        Khóa dòng lượt thuê nên bấm 2 lần hoặc hai người cùng chốt thì yêu cầu sau nhận 409.
        """
        tenancy = self.tenancies.get_for_update(hid, tenancy_id)
        if tenancy is None:
            raise not_found("Không tìm thấy lượt thuê")
        if tenancy.end_date is not None:
            raise AppError(409, "Lượt thuê này đã trả phòng")
        if data.end_date < tenancy.start_date:
            raise AppError(422, "Ngày trả phòng không được trước ngày vào ở")
        if data.end_date > today:
            raise AppError(422, "Chỉ chốt trả phòng khi người thuê đã trả phòng (ngày trả không sau hôm nay)")
        proposal = self._proposal(hid, tenancy, data.end_date)
        note = (data.note or "").strip() or None
        if data.waived and proposal.eligible:
            raise AppError(422, "Người thuê đủ điều kiện hoàn cọc, không cần du di")
        if data.waived and note is None:
            raise AppError(422, "Du di hoàn cọc phải ghi lý do")
        damage_note = (data.damage_note or "").strip() or None
        if data.damage_deduction > 0 and damage_note is None:
            raise AppError(422, "Khấu trừ hư hỏng phải ghi lý do")
        refund = proposal.outcome != "forfeit" or data.waived
        if data.damage_deduction > 0 and not refund:
            raise AppError(422, "Không hoàn cọc thì không khấu trừ hư hỏng vào cọc")
        # có lý do chính đáng: chỉ trừ phí (vd môi giới); không thì trừ theo đề xuất (một phần cọc khi báo trễ)
        penalty = 0 if not refund else (proposal.justified_fee if data.waived else proposal.penalty)

        final = self.billing.build_final_invoice(
            hid,
            user_id,
            tenancy.id,
            FinalInvoiceIn(
                end_date=data.end_date,
                readings=[{"meter_id": r.meter_id, "reading": r.reading} for r in data.readings],
                cleaning_waived=data.cleaning_waived,
            ),
            today,
            credit_unused=refund,  # mất cọc thì không trả lại tiền đã thu trước cho ngày chưa ở
        )
        self.billing.send_final_invoice(hid, user_id, final)
        # Nợ = hóa đơn cuối kỳ (BA BR-06). Hóa đơn tháng chưa trả sẽ tính thêm khi có ghi nhận thanh toán (F08).
        # Không hoàn cọc thì nhà giữ cọc, nhưng hóa đơn cuối kỳ âm (thu trước dư) vẫn phải trả lại người thuê.
        deductions = penalty + (data.damage_deduction if refund else 0)
        refund_amount, still_owed = calc.settle_deposit(tenancy.deposit, final.total, deductions, refund)

        tenancy.end_date = data.end_date
        tenancy.refund_decision = "refund" if refund else "no_refund"
        tenancy.refund_waived = data.waived
        tenancy.refund_note = note
        tenancy.refund_amount = refund_amount
        tenancy.penalty_amount = penalty
        tenancy.damage_deduction = data.damage_deduction if refund else 0
        tenancy.damage_note = damage_note if refund else None
        self.tenancies.end_vehicles(hid, tenancy.id, data.end_date)

        locked_user_id = None
        tenant = self.tenancies.get_tenant_user(hid, tenancy)
        if tenant is not None and not self.tenancies.user_has_other_active_tenancy(tenant.id, tenancy.id):
            tenant.status = "locked"  # FR-AUTH-05: khóa, giữ lịch sử hóa đơn
            tenant.token_version += 1  # thu hồi phiên đăng nhập đang mở
            locked_user_id = tenant.id

        self.tenancies.add_audit_log(
            hid,
            user_id,
            "move_out",
            "tenancies",
            tenancy.id,
            before={"end_date": None},
            after={
                "end_date": data.end_date.isoformat(),
                "notice_days": proposal.notice_days,
                "months_stayed": proposal.months_stayed,
                "eligible": proposal.eligible,
                "refund_decision": tenancy.refund_decision,
                "refund_waived": data.waived,
                "refund_note": note,
                "final_invoice_id": final.id,
                "final_invoice_total": final.total,
                "outcome": proposal.outcome,
                "penalty_amount": penalty,
                "damage_deduction": tenancy.damage_deduction,
                "refund_amount": refund_amount,
                "still_owed": still_owed,
                "locked_user_id": locked_user_id,
            },
        )
        self.tenancies.commit()
        return MoveOutResult(
            tenancy=self.get(hid, tenancy.id),
            final_invoice_id=final.id,
            final_invoice_total=final.total,
            deposit=tenancy.deposit,
            penalty_amount=penalty,
            damage_deduction=tenancy.damage_deduction,
            refund_amount=refund_amount,
            still_owed=still_owed,
        )
