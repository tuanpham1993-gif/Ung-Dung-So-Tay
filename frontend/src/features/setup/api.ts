// Gọi API thiết lập nhà (FR-SET-01..09). Kiểu dữ liệu khớp schemas/*.py của backend.
import { api } from "@/lib/api";

export type RoomType = "rental" | "family" | "vacant" | "inactive";
export const ROOM_TYPE_LABELS: Record<RoomType, string> = {
  rental: "Cho thuê",
  family: "Người nhà",
  vacant: "Trống",
  inactive: "Ngưng sử dụng",
};

export type Household = {
  id: number;
  name: string;
  closing_day: number | null;
  /** Đề nghị đổi ngày chốt đang chờ chủ nhà xác nhận từ kỳ `pending_closing_from` (BR-27). */
  pending_closing_day?: number | null;
  pending_closing_from?: string | null;
  due_days: number | null;
  reminder_day: number | null;
  utility_bill_reminder_day: number | null;
  prepaid_refund_mode: "refund_by_days" | "no_refund";
  rounding: "none" | "total" | "line";
  refund_notice_days: number | null;
  refund_min_stay_months: number | null;
  move_out_cleaning_fee: number;
  no_notice_penalty_percent: number | null;
  justified_exit_fee: number;
  utility_variance_mode: "owner_bears" | "split_by_usage";
  bank_code: string | null;
  bank_account_no: string | null;
  bank_account_name: string | null;
  electricity_max_unit_price: number | null;
  setup_completed: boolean;
  house_kind?: HouseKind | null;
  address_line?: string | null;
  province_code?: string | null;
  province_name?: string | null;
  ward_code?: string | null;
  ward_name?: string | null;
};

/** Kiểu nhà khi đăng ký (F02, 16/12/2026). Chỉ hai kiểu đầu đang làm; hai kiểu sau bấm vào ra 404. */
export type HouseKind = "multi_floor" | "row_house" | "whole_house" | "mini_apartment";
export type Profile = {
  display_name: string;
  birth_date: string | null;
  gender: "male" | "female" | "other" | null;
  phone: string | null;
};
export type AdminUnit = { code: string; name: string };
export type HouseholdPatch = Partial<Omit<Household, "id" | "setup_completed">>;

export type Building = { id: number; name: string; sort_order: number };
export type Floor = { id: number; building_id: number | null; name: string; sort_order: number };
export type Room = {
  id: number;
  building_id: number | null;
  floor_id: number | null;
  code: string;
  type: RoomType;
  category_id?: number | null;
};
/** Loại phòng của nhà (vd Phòng lớn tối đa 5 người): chọn từ danh sách cho từng phòng. */
export type RoomCategory = {
  id: number;
  name: string;
  max_people: number | null;
  suggested_rent: number | null;
  sort_order: number;
};
export type RoomCategoryInput = { name?: string; max_people?: number | null; suggested_rent?: number | null };
export type Structure = { buildings: Building[]; floors: Floor[]; rooms: Room[] };

export type BulkStructure = {
  buildings: {
    name: string | null;
    floors: { name: string | null; rooms: { code: string; type: RoomType; category_id?: number | null }[] }[];
  }[];
};

export type CalcMethod =
  "meter" | "utility_bill_split" | "per_person" | "per_room" | "per_vehicle" | "fixed" | "one_time";
export type MeterType = "electric" | "water";

export type FeeTemplate = {
  id: number;
  name: string;
  calc_method: CalcMethod;
  meter_type: MeterType | null;
  is_rent: boolean;
  prorate: boolean;
  active: boolean;
  current_unit_price: number | null;
};

export type FeePreset = {
  name: string;
  calc_method: CalcMethod;
  meter_type: MeterType | null;
  is_rent: boolean;
  prorate: boolean;
  hint: string;
};
export type HouseTypePreset = {
  key: string;
  label: string;
  description: string;
  has_buildings: boolean;
  has_floors: boolean;
};
export type Presets = { house_types: HouseTypePreset[]; fees: FeePreset[]; vehicle_types: string[] };

export type VehicleType = { id: number; name: string; monthly_price: number; active: boolean };

export type Meter = {
  id: number;
  name: string;
  meter_type: MeterType;
  kind: "private" | "shared";
  split_method: "equal" | "by_people" | "by_ratio" | null;
  pricing_mode: "fixed" | "utility_bill";
  initial_reading: number;
  active: boolean;
  rooms: { room_id: number; ratio_bp: number | null }[];
};
export type MeterInput = {
  name: string;
  meter_type: MeterType;
  kind: "private" | "shared";
  split_method?: "equal" | "by_people";
  pricing_mode: "fixed" | "utility_bill";
  rooms: { room_id: number }[];
};

export type PreviewLine = {
  fee_id: number;
  name: string;
  calc_method: CalcMethod;
  quantity: number | null;
  unit_price: number | null;
  amount: number | null;
  note: string | null;
  monthly: boolean;
};
export type FeePrice = {
  id: number;
  fee_template_id: number;
  building_id: number | null;
  floor_id: number | null;
  room_id: number | null;
  unit_price: number;
  effective_from: string;
};

export type Preview = { lines: PreviewLine[]; subtotal: number; total: number; rounded: boolean; incomplete: boolean };

const BASE = "/households/current";
const post = <T>(path: string, body: unknown) => api<T>(path, { method: "POST", body: JSON.stringify(body) });
const patch = <T>(path: string, body: unknown) => api<T>(path, { method: "PATCH", body: JSON.stringify(body) });
const put = <T>(path: string, body: unknown) => api<T>(path, { method: "PUT", body: JSON.stringify(body) });

export const listBanks = () => api<{ code: string; name: string }[]>("/setup/banks");
export const getHousehold = () => api<Household>(BASE);
export const updateHousehold = (data: HouseholdPatch) => patch<Household>(BASE, data);
export const confirmClosingDay = () => post<Household>(`${BASE}/closing-day/confirm`, {});
export const cancelClosingDay = () => post<Household>(`${BASE}/closing-day/cancel`, {});
export const completeSetup = () => post<Household>(`${BASE}/complete-setup`, {});
export const getProfile = () => api<Profile>("/auth/me/profile");
export const updateProfile = (data: Partial<Profile>) => patch<Profile>("/auth/me/profile", data);
export const registerHouse = (data: {
  house_kind?: HouseKind;
  address_line: string;
  province_code: string;
  ward_code: string;
}) => put<{ household: Household; warnings: string[] }>(`${BASE}/registration`, data);
export const listProvinces = () => api<AdminUnit[]>("/admin-units/provinces");
export const listWards = (provinceCode: string) => api<AdminUnit[]>(`/admin-units/provinces/${provinceCode}/wards`);
export const getStructure = () => api<Structure>(`${BASE}/structure`);
export const bulkStructure = (data: BulkStructure) => post<Structure>(`${BASE}/structure/bulk`, data);
export const updateRoom = (id: number, data: { code?: string; type?: RoomType; category_id?: number | null }) =>
  patch<Room>(`${BASE}/rooms/${id}`, data);
export const listRoomCategories = () => api<RoomCategory[]>(`${BASE}/room-categories`);
export const createRoomCategory = (data: RoomCategoryInput) => post<RoomCategory>(`${BASE}/room-categories`, data);
export const updateRoomCategory = (id: number, data: RoomCategoryInput) =>
  patch<RoomCategory>(`${BASE}/room-categories/${id}`, data);
export const deleteRoomCategory = (id: number) =>
  api<void>(`${BASE}/room-categories/${id}`, { method: "DELETE" });
export const getPresets = () => api<Presets>("/setup/presets");
export const listFees = () => api<FeeTemplate[]>("/fees");
export const createFee = (data: {
  name: string;
  calc_method: CalcMethod;
  meter_type: MeterType | null;
  is_rent: boolean;
  prorate: boolean;
  unit_price: number | null;
  effective_from: string;
}) => post<FeeTemplate>("/fees", data);
export const setRoomPrices = (
  feeId: number,
  data: { unit_price: number; effective_from: string; room_ids: number[] },
) => put(`/fees/${feeId}/prices`, data);
export const listAllFees = () => api<FeeTemplate[]>("/fees?include_inactive=true");
export const updateFee = (id: number, data: { name?: string; prorate?: boolean; active?: boolean }) =>
  patch<FeeTemplate>(`/fees/${id}`, data);
export const listFeePrices = (feeId: number) => api<FeePrice[]>(`/fees/${feeId}/prices`);
export const setFeePrice = (
  feeId: number,
  data: { unit_price: number; effective_from: string; room_ids?: number[] },
) => put<FeePrice[]>(`/fees/${feeId}/prices`, data);
export const deleteFeePrice = (feeId: number, priceId: number) =>
  api<void>(`/fees/${feeId}/prices/${priceId}`, { method: "DELETE" });
export type ResolvedPrice = {
  room_id: number;
  applies: boolean;
  unit_price: number | null;
  level: "room" | "floor" | "building" | "household" | null;
};
export const getResolvedPrices = (feeId: number, period: string) =>
  api<ResolvedPrice[]>(`/fees/${feeId}/resolved?period=${period}`);
/** Bật/tắt một khoản phí cho một phòng (ghi đè phạm vi của khoản phí, BR-02). */
export const setRoomFee = (feeId: number, roomId: number, enabled: boolean | null) =>
  put<void>(`/fees/${feeId}/rooms/${roomId}`, { enabled });
/** Sao chép bật/tắt phí và giá riêng từ một phòng sang các phòng khác (FR-SET-04). */
export const copyFeesFromRoom = (sourceRoomId: number, targetRoomIds: number[]) =>
  post<{ copied_rooms: number }>("/fees/copy-from-room", {
    source_room_id: sourceRoomId,
    target_room_ids: targetRoomIds,
  });
export const listAllMeters = () => api<Meter[]>("/meters?include_inactive=true");
export const updateMeter = (
  id: number,
  data: {
    name?: string;
    split_method?: "equal" | "by_people" | "by_ratio";
    pricing_mode?: "fixed" | "utility_bill";
    initial_reading?: number;
    active?: boolean;
  },
) => patch<Meter>(`/meters/${id}`, data);
export const setMeterRooms = (id: number, rooms: { room_id: number; ratio_bp?: number }[]) =>
  put<Meter>(`/meters/${id}/rooms`, rooms);
export const updateVehicleType = (id: number, data: { name?: string; monthly_price?: number; active?: boolean }) =>
  patch<VehicleType>(`${BASE}/vehicle-types/${id}`, data);
export const listVehicleTypes = () => api<VehicleType[]>(`${BASE}/vehicle-types`);
export const createVehicleType = (data: { name: string; monthly_price: number }) =>
  post<VehicleType>(`${BASE}/vehicle-types`, data);
export const listMeters = () => api<Meter[]>("/meters");
export const createMeter = (data: MeterInput) => post<Meter>("/meters", data);
export const previewInvoice = (data: {
  room_id: number;
  electric_units: number;
  water_units: number;
  people: number;
  vehicles: Record<number, number>;
}) => post<Preview & { room_id: number }>("/setup/preview-invoice", data);

/** Ngày đầu tháng hiện tại, dạng YYYY-MM-DD: kỳ bắt đầu áp dụng giá lúc thiết lập. */
export function currentPeriodStart(): string {
  const now = new Date();
  return `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, "0")}-01`;
}
