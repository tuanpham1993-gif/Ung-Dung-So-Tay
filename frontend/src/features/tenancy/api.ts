// Gọi API lượt thuê (FR-ROOM-02). Kiểu dữ liệu khớp schemas/tenancies.py của backend.
import { api } from "@/lib/api";

export type TenancyVehicle = { id: number; vehicle_type_id: number; plate: string | null; start_date: string };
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
  vehicles: TenancyVehicle[];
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

const json = (method: string, body: unknown) => ({ method, body: JSON.stringify(body) });

export const listTenancies = () => api<Tenancy[]>("/tenancies");
export const checkIn = (data: CheckInInput) => api<Tenancy>("/tenancies", json("POST", data));
export const updateTenancy = (
  id: number,
  data: { display_name?: string; phone?: string | null; people_count?: number; deposit?: number },
) => api<Tenancy>(`/tenancies/${id}`, json("PATCH", data));
export const addVehicle = (id: number, data: { vehicle_type_id: number; plate: string | null }) =>
  api<Tenancy>(`/tenancies/${id}/vehicles`, json("POST", data));
export const removeVehicle = (id: number, vehicleId: number) =>
  api<Tenancy>(`/tenancies/${id}/vehicles/${vehicleId}`, { method: "DELETE" });

/** Ngày hôm nay theo giờ máy, dạng YYYY-MM-DD (ngày vào ở mặc định). */
export function today(): string {
  const d = new Date();
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
}
