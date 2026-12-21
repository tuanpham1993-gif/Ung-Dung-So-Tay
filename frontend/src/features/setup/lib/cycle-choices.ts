// Các mức chọn ở bước "Chu kỳ thu tiền" (điều kiện hoàn cọc, phí trả phòng). Thuần, không gọi mạng.
export type Choice = { value: string; label: string };

export const money = (n: number) => `${n.toLocaleString("vi-VN")}đ`;

/** Dãy số nguyên từ `from` đến `to` (gồm cả hai), bước `step`. */
export function range(from: number, to: number, step = 1): number[] {
  const out: number[] = [];
  for (let n = from; n <= to; n += step) out.push(n);
  return out;
}

/** Giá phòng chọn từ danh sách: 1.000.000đ đến 30.000.000đ, bước 100.000đ. Giá đã lưu ngoài danh sách vẫn hiện. */
export const RENT_PRICES: Choice[] = range(1_000_000, 30_000_000, 100_000).map((n) => ({
  value: String(n),
  label: money(n),
}));

export const MIN_EXIT_FEE = 300_000;
export const NOTICE_DAYS: Choice[] = range(1, 30).map((n) => ({ value: String(n), label: `${n} ngày` }));
export const MIN_STAY_MONTHS: Choice[] = range(1, 12).map((n) => ({ value: String(n), label: `${n} tháng` }));
// BA BR-24 chỉ ghi 100/50/20; mức 70% do chủ dự án thêm (22/12/2026), chờ cập nhật BA.
export const PENALTY_PERCENTS: Choice[] = [20, 50, 70, 100].map((n) => ({ value: String(n), label: `${n}% tiền cọc` }));
export const CLEANING_FEES: Choice[] = range(100_000, 500_000, 50_000).map((n) => ({
  value: String(n),
  label: money(n),
}));

/** Mức "chỉ trừ khi có lý do chính đáng": từ 300.000đ đến giá phòng cao nhất (bước 100.000đ); giá phòng là mức cuối. */
export function exitFeeChoices(maxRent: number): Choice[] {
  const cap = Math.max(maxRent, MIN_EXIT_FEE);
  const values = range(MIN_EXIT_FEE, cap, 100_000);
  if (values[values.length - 1] !== cap) values.push(cap);
  return values.map((n) => ({ value: String(n), label: money(n) }));
}
