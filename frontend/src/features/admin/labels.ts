import type { AccountStatus, HouseholdStatus, PlanCode } from "./types";

export const PLAN_LABEL: Record<PlanCode, string> = {
  mien_phi: "Miễn phí",
  tien_loi: "Tiện lợi",
  nha_lon: "Nhà lớn",
};

export const STATUS_LABEL: Record<HouseholdStatus, string> = {
  dung_thu: "Dùng thử",
  tra_phi: "Trả phí",
  an_han: "Ân hạn",
  mien_phi: "Miễn phí",
};

export const STATUS_STYLE: Record<HouseholdStatus, string> = {
  dung_thu: "bg-sky-100 text-sky-800",
  tra_phi: "bg-emerald-100 text-emerald-800",
  an_han: "bg-amber-100 text-amber-800",
  mien_phi: "bg-gray-100 text-gray-700",
};

export const ACCOUNT_LABEL: Record<AccountStatus, string> = {
  hoat_dong: "Đang hoạt động",
  bi_khoa: "Đã khóa",
};

/** Ngày "hôm nay" cố định cho bản demo để số liệu luôn khớp. */
export const DEMO_TODAY = "2026-12-14";

export function daysBetween(fromIso: string, toIso: string): number {
  const ms = Date.parse(toIso) - Date.parse(fromIso);
  return Math.round(ms / 86_400_000);
}

export function addMonths(iso: string, months: number): string {
  const d = new Date(iso + "T00:00:00Z");
  d.setUTCMonth(d.getUTCMonth() + months);
  return d.toISOString().slice(0, 10);
}

export function formatDate(iso: string | null): string {
  if (!iso) return "—";
  const [y, m, d] = iso.slice(0, 10).split("-");
  return `${d}/${m}/${y}`;
}
