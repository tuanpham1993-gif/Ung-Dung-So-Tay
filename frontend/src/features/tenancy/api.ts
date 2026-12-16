// Gọi API lượt thuê (FR-ROOM-02). Kiểu dữ liệu khớp schemas/tenancies.py của backend.
import type { ReadingRow } from "@/features/billing/api";
import { api } from "@/lib/api";

export type TenancyVehicle = {
  id: number;
  vehicle_type_id: number;
  plate: string | null;
  start_date: string;
};
export type Tenancy = {
  id: number;
  room_id: number;
  display_name: string;
  phone: string | null;
  people_count: number;
  start_date: string;
  notice_date: string | null;
  end_date: string | null;
  deposit: number;
  refund_decision: "refund" | "no_refund" | null;
  refund_waived: boolean;
  refund_note: string | null;
  refund_amount: number | null;
  damage_deduction: number;
  damage_note: string | null;
  penalty_amount: number;
  vehicles: TenancyVehicle[];
};
export type RefundProposal = {
  eligible: boolean;
  /** full: hoàn cọc; late_notice: ở đủ tháng nhưng báo trễ, trừ `penalty` rồi hoàn; forfeit: mất cọc */
  outcome: "full" | "late_notice" | "forfeit";
  penalty: number;
  justified_fee: number;
  reasons: string[];
  notice_date: string;
  end_date: string;
  notice_days: number;
  months_stayed: number;
  min_notice_days: number;
  min_stay_months: number;
  deposit: number;
};
export type CheckInInput = {
  room_id: number;
  display_name: string;
  phone: string | null;
  people_count: number;
  start_date: string;
  deposit: number;
  vehicles: { vehicle_type_id: number; plate: string | null }[];
};

const json = (method: string, body: unknown) => ({
  method,
  body: JSON.stringify(body),
});

export const listTenancies = () => api<Tenancy[]>("/tenancies");
export const checkIn = (data: CheckInInput) => api<Tenancy>("/tenancies", json("POST", data));
export const updateTenancy = (
  id: number,
  data: {
    display_name?: string;
    phone?: string | null;
    people_count?: number;
    deposit?: number;
  },
) => api<Tenancy>(`/tenancies/${id}`, json("PATCH", data));
export const addVehicle = (id: number, data: { vehicle_type_id: number; plate: string | null }) =>
  api<Tenancy>(`/tenancies/${id}/vehicles`, json("POST", data));
export const removeVehicle = (id: number, vehicleId: number) =>
  api<Tenancy>(`/tenancies/${id}/vehicles/${vehicleId}`, { method: "DELETE" });

// Trả phòng, hoàn cọc (FR-ROOM-09, BR-20, BR-22)
export const recordMoveOutNotice = (id: number, notice_date: string) =>
  api<Tenancy>(`/tenancies/${id}/move-out-notice`, json("POST", { notice_date }));
export const getRefundProposal = (id: number, end_date: string) =>
  api<RefundProposal>(`/tenancies/${id}/refund-proposal?end_date=${encodeURIComponent(end_date)}`);
export type MoveOutInput = {
  end_date: string;
  waived: boolean;
  note: string | null;
  readings: { meter_id: number; reading: number }[];
  damage_deduction: number;
  damage_note: string | null;
  cleaning_waived: boolean;
};
/** Kết quả tất toán (BR-06): refund_amount trả lại người thuê, still_owed người thuê còn nợ. */
export type MoveOutResult = {
  tenancy: Tenancy;
  final_invoice_id: number;
  final_invoice_total: number;
  deposit: number;
  penalty_amount: number;
  damage_deduction: number;
  refund_amount: number;
  still_owed: number;
};
export const moveOut = (id: number, data: MoveOutInput) =>
  api<MoveOutResult>(`/tenancies/${id}/move-out`, json("POST", data));
/** Đồng hồ riêng của phòng kèm chỉ số cũ, để ghi chỉ số ngày trả phòng. */
export const getFinalMeters = (id: number, end_date: string) =>
  api<ReadingRow[]>(`/billing/tenancies/${id}/final-meters?end_date=${encodeURIComponent(end_date)}`);

/** Ngày hôm nay theo giờ máy, dạng YYYY-MM-DD (ngày vào ở mặc định). */
export function today(): string {
  const d = new Date();
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
}
