// Gọi API kỳ, chỉ số, hóa đơn điện lực, hóa đơn phòng (F07). Kiểu dữ liệu khớp backend/app/schemas/billing.py.
import { api } from "@/lib/api";

export type Period = { id: number; year: number; month: number; start_date: string; end_date: string; status: string };
export type ReadingRow = {
  meter_id: number;
  meter_name: string;
  meter_type: "electric" | "water";
  kind: "private" | "shared";
  pricing_mode: "fixed" | "utility_bill";
  previous_reading: number;
  reading: number | null;
  read_on: string | null;
  replacement_reason: string | null;
  old_meter_end: number | null;
  new_meter_start: number | null;
  usage: number | null;
};
export type ReadingInput = {
  reading: number;
  read_on: string;
  replacement_reason?: string | null;
  old_meter_end?: number | null;
  new_meter_start?: number | null;
};
export type UtilityBill = {
  id: number;
  meter_id: number | null;
  total_amount: number;
  total_kwh: number;
  image_url: string | null;
  average_unit_price: number;
};
export type Variance = { bill_total: number; collected_from_rooms: number; variance: number };
export type InvoiceLine = {
  id: number;
  label: string;
  quantity: number;
  unit_price: number;
  days: number | null;
  period_days: number | null;
  amount: number;
  meta: Record<string, unknown> | null;
};
export type Invoice = {
  id: number;
  room_id: number;
  room_code: string;
  tenancy_id: number;
  tenant_name: string;
  kind: "monthly" | "move_in" | "final" | "adjustment";
  adjusts_invoice_id: number | null;
  status: "draft" | "sent" | "partially_paid" | "paid";
  display_status: "draft" | "sent" | "partially_paid" | "paid" | "overdue";
  subtotal: number;
  rounding_adjustment: number;
  total: number;
  paid_amount: number;
  due_date: string | null;
  sent_at: string | null;
  warnings: string[];
  note: string | null;
  lines: InvoiceLine[];
};

const json = (method: string, body?: unknown) => ({
  method,
  body: body === undefined ? undefined : JSON.stringify(body),
});
const P = (y: number, m: number) => `/billing/periods/${y}/${m}`;

export const getPeriod = (y: number, m: number) => api<Period>(P(y, m));
export const listReadings = (y: number, m: number) => api<ReadingRow[]>(`${P(y, m)}/readings`);
export const saveReading = (y: number, m: number, meterId: number, data: ReadingInput) =>
  api<ReadingRow>(`${P(y, m)}/readings/${meterId}`, json("PUT", data));
export const listUtilityBills = (y: number, m: number) => api<UtilityBill[]>(`${P(y, m)}/utility-bills`);
export const saveUtilityBill = (y: number, m: number, data: { total_amount: number; total_kwh: number }) =>
  api<UtilityBill>(`${P(y, m)}/utility-bills`, json("PUT", data));
export const getVariance = (y: number, m: number) => api<Variance | null>(`${P(y, m)}/utility-variance`);
export const listInvoices = (y: number, m: number) => api<Invoice[]>(`${P(y, m)}/invoices`);
export const generateInvoices = (y: number, m: number) =>
  api<{ invoices: Invoice[]; skipped: { room_code: string; reason: string }[] }>(
    `${P(y, m)}/invoices/generate`,
    json("POST"),
  );
export const sendAll = (y: number, m: number) =>
  api<{ sent: Invoice[]; not_ready: Invoice[] }>(`${P(y, m)}/invoices/send`, json("POST"));
export const sendInvoice = (id: number) => api<Invoice>(`/billing/invoices/${id}/send`, json("POST"));
export const cancelInvoice = (id: number) => api<Invoice>(`/billing/invoices/${id}/cancel`, json("POST"));
/** Chưa có chỉ số: gửi trước tiền phòng và phí cố định, điện nước gộp vào lần sau. */
export const sendRentOnly = (id: number) =>
  api<Invoice>(`/billing/invoices/${id}/send-rent-only`, json("POST", {}));
export const getMoveInMeters = (tenancyId: number) =>
  api<ReadingRow[]>(`/billing/tenancies/${tenancyId}/move-in-meters`);
export const saveMoveInReadings = (tenancyId: number, readings: { meter_id: number; reading: number }[]) =>
  api<ReadingRow[]>(`/billing/tenancies/${tenancyId}/move-in-readings`, json("PUT", { readings }));
export const addAdjustment = (id: number, data: { label: string; amount: number; note: string }) =>
  api<Invoice>(`/billing/invoices/${id}/adjustments`, json("POST", data));

// --- thanh toán của hóa đơn: mã chuyển khoản, VietQR, trang xem công khai (F08 FR-ROOM-05, BR-05, BR-30) ---
export type BankAccount = { bank_name: string; account_no: string; account_name: string | null };
export type QrMissing = "no_bank" | "no_amount" | "not_sent" | "no_code";
export type PaymentInfo = {
  transfer_code: string | null;
  amount_due: number;
  bank: BankAccount | null;
  qr_svg: string | null;
  qr_missing: QrMissing | null;
  public_path: string | null;
};
export type PublicInvoice = {
  room_code: string;
  tenant_name: string;
  kind: Invoice["kind"];
  status: Invoice["status"];
  display_status: Invoice["display_status"];
  due_date: string | null;
  lines: {
    label: string;
    quantity: number;
    unit_price: number;
    days: number | null;
    period_days: number | null;
    amount: number;
    detail: Record<string, unknown> | null;
  }[];
  rounding_adjustment: number;
  total: number;
  paid_amount: number;
  amount_due: number;
  transfer_code: string | null;
  bank: BankAccount | null;
  qr_svg: string | null;
  qr_missing: QrMissing | null;
};
export const getPaymentInfo = (invoiceId: number) => api<PaymentInfo>(`/billing/invoices/${invoiceId}/payment-info`);
export const assignTransferCode = (invoiceId: number) =>
  api<PaymentInfo>(`/billing/invoices/${invoiceId}/transfer-code`, { method: "POST" });
export const getPublicInvoice = (token: string) => api<PublicInvoice>(`/public/invoices/${encodeURIComponent(token)}`);

export const STATUS_LABELS: Record<Invoice["display_status"], string> = {
  draft: "Nháp",
  sent: "Đã gửi, chờ thu",
  partially_paid: "Trả một phần",
  paid: "Đã thu",
  overdue: "Quá hạn",
};
export const KIND_LABELS: Record<Invoice["kind"], string> = {
  monthly: "Hóa đơn tháng",
  move_in: "Thu khi vào ở",
  final: "Cuối kỳ (trả phòng)",
  adjustment: "Điều chỉnh",
};

/** Kỳ mặc định: tháng này. Hóa đơn tháng M = tiền phòng tháng M + điện nước chốt trong tháng M. */
export function defaultPeriod(today = new Date()): { year: number; month: number } {
  return { year: today.getFullYear(), month: today.getMonth() + 1 };
}

export function shiftPeriod(p: { year: number; month: number }, delta: number) {
  const index = p.year * 12 + (p.month - 1) + delta;
  return { year: Math.floor(index / 12), month: (index % 12) + 1 };
}

export const vnDate = (iso: string) => iso.split("-").reverse().join("/");

// --- thu tiền (F08 FR-ROOM-06) và bảng thu của kỳ (FR-ROOM-01) ---
export type TenantStatus = "no_invoice" | "draft" | "waiting" | "partial" | "paid" | "overdue" | "refund";
export type CollectionInvoice = {
  id: number;
  kind: Invoice["kind"];
  status: Invoice["status"];
  display_status: Invoice["display_status"];
  total: number;
  paid_amount: number;
  remaining: number;
  due_date: string | null;
};
export type CollectionTenant = {
  tenancy_id: number;
  tenant_name: string;
  moved_out: boolean;
  status: TenantStatus;
  billed: number;
  paid: number;
  owed: number;
  invoices: CollectionInvoice[];
};
export type CollectionRoom = {
  room_id: number;
  room_code: string;
  room_type: "rental" | "family" | "vacant" | "inactive";
  tenants: CollectionTenant[];
};
export type Collection = {
  period_id: number;
  start_date: string;
  end_date: string;
  billed: number;
  paid: number;
  owed: number;
  groups: { name: string; rooms: CollectionRoom[] }[];
};
export type Payment = {
  id: number;
  invoice_id: number;
  amount: number;
  method: "cash" | "transfer" | "bank";
  paid_on: string;
  received_by_name: string;
  note: string | null;
  created_at: string;
  voided: boolean;
  void_reason: string | null;
  voided_by_name: string | null;
};
export type PaymentInput = {
  amount?: number;
  method: "cash" | "transfer";
  paid_on?: string;
  note?: string;
  idempotency_key: string;
};

export const getCollection = (y: number, m: number) => api<Collection>(`${P(y, m)}/collection`);
export const listPayments = (invoiceId: number) => api<Payment[]>(`/billing/invoices/${invoiceId}/payments`);
export const recordPayment = (invoiceId: number, data: PaymentInput) =>
  api<{ payment: Payment; invoice: Invoice }>(`/billing/invoices/${invoiceId}/payments`, json("POST", data));
export const voidPayment = (paymentId: number, reason: string) =>
  api<{ payment: Payment; invoice: Invoice }>(`/billing/payments/${paymentId}/void`, json("POST", { reason }));
