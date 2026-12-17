// Nhãn và quy tắc hiển thị của màn Thu tiền tháng (F08 FR-ROOM-06, F07 FR-ROOM-01). Hàm thuần, có test.
import type { CollectionInvoice, TenantStatus } from "../api";

export const TENANT_STATUS: Record<TenantStatus, { label: string; tone: "muted" | "wait" | "ok" | "bad" | "info" }> = {
  no_invoice: { label: "Chưa lập hóa đơn", tone: "muted" },
  draft: { label: "Chưa gửi", tone: "muted" },
  waiting: { label: "Chờ thu", tone: "wait" },
  partial: { label: "Thu một phần", tone: "wait" },
  paid: { label: "Đã thu", tone: "ok" },
  overdue: { label: "Quá hạn", tone: "bad" },
  refund: { label: "Còn phải trả lại", tone: "info" },
};

/** Hóa đơn còn phải thu (hoặc trả lại) của một người, theo thứ tự hiện trên màn. */
export function openInvoices(invoices: CollectionInvoice[]): CollectionInvoice[] {
  return invoices.filter((i) => i.status !== "draft" && i.remaining !== 0);
}

/** "3.000.000", "3000000", "3 triệu" gõ nhầm chữ → chỉ lấy chữ số. Rỗng → null. */
export function parseAmount(text: string): number | null {
  const d = text.replace(/\D/g, "");
  return d ? Number(d) : null;
}

/** Lỗi số tiền nhập trong khung Đã thu, hoặc "" nếu được. remaining âm = trả lại cho người thuê. */
export function amountError(amount: number | null, remaining: number): string {
  if (amount === null || amount === 0) return "Nhập số tiền";
  if (amount > Math.abs(remaining)) return `Lớn hơn số còn lại ${Math.abs(remaining).toLocaleString("vi-VN")}đ`;
  return "";
}

/** Mã chống trùng cho một lần bấm: giữ nguyên khi gửi lại sau lỗi mạng, đổi khi mở khung mới. */
export function newIdempotencyKey(): string {
  const c = globalThis.crypto;
  if (c && "randomUUID" in c) return c.randomUUID().replace(/-/g, "");
  return Date.now().toString(36) + Math.random().toString(36).slice(2, 12);
}

export const METHOD_LABELS = { cash: "Tiền mặt", transfer: "Chuyển khoản", bank: "Ngân hàng tự khớp" } as const;
