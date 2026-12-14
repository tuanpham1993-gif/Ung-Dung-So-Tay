// Tiền nhận từ API là số nguyên đồng; chỉ định dạng ở giao diện.
export function formatVnd(amount: number): string {
  return amount.toLocaleString("vi-VN") + "đ";
}
