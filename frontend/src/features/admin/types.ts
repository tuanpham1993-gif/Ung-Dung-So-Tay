// Kiểu dữ liệu trang quản trị (SRS 3.8). Khi có API thật, các kiểu này khớp với schema backend.
export type PlanCode = "mien_phi" | "tien_loi" | "nha_lon";
export type HouseholdStatus = "dung_thu" | "tra_phi" | "an_han" | "mien_phi";
export type AccountStatus = "hoat_dong" | "bi_khoa";

export interface Household {
  id: string;
  name: string;
  ownerName: string;
  ownerPhone: string;
  rooms: number;
  plan: PlanCode;
  status: HouseholdStatus;
  /** Ngày hết hạn gói hoặc hết dùng thử (yyyy-mm-dd); null với gói Miễn phí */
  expiresOn: string | null;
  createdOn: string;
  accountStatus: AccountStatus;
}

export interface PlanPayment {
  id: string;
  householdId: string;
  paidOn: string;
  plan: PlanCode;
  months: number;
  amount: number;
  method: "chuyen_khoan" | "tien_mat";
  note?: string;
}

export interface BankTransaction {
  id: string;
  receivedAt: string;
  amount: number;
  content: string;
  matchedHouseholdId: string | null;
}

export interface PlanPrice {
  plan: Exclude<PlanCode, "mien_phi">;
  months: number;
  price: number;
}

export interface PlanSettings {
  trialDays: number;
  graceDays: number;
  roomLimit: Record<PlanCode, number | null>;
  prices: PlanPrice[];
}

export interface AdminLog {
  id: string;
  at: string;
  actor: string;
  action: string;
  householdId: string | null;
  reason: string;
}
