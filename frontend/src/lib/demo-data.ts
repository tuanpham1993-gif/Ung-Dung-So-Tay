export const invoiceLines = [
  { label: "Tiền phòng", detail: "1 tháng", amount: 2_000_000 },
  { label: "Điện", detail: "92 số × 3.500đ", amount: 322_000 },
  { label: "Nước", detail: "2 người × 100.000đ", amount: 200_000 },
  { label: "Wifi, rác", detail: "Cố định", amount: 100_000 },
];

export const rooms = [
  { id: "P1", tenant: "Anh Minh", people: 3, amount: 3_425_000, status: "paid" as const },
  { id: "P2", tenant: "Chị Hạnh", people: 1, amount: 1_945_000, status: "paid" as const },
  { id: "P3", tenant: "Chị Lan", people: 2, amount: 2_622_000, status: "unpaid" as const },
  { id: "P4", tenant: "Anh Phúc", people: 1, amount: 1_910_000, status: "paid" as const },
  { id: "P5", tenant: "Chị Ngọc", people: 1, amount: 1_994_000, status: "late" as const },
  { id: "P6", tenant: "Anh Quân", people: 1, amount: 1_931_000, status: "paid" as const },
  { id: "P7", tenant: "Chị Thư", people: 1, amount: 1_959_000, status: "paid" as const },
  { id: "P8", tenant: "Em gái", people: 1, amount: 0, status: "family" as const },
  { id: "P9", tenant: "Anh Hải", people: 1, amount: 1_903_000, status: "paid" as const },
  { id: "P10", tenant: "Bạn", people: 1, amount: 0, status: "free" as const },
];

export const notifications = [
  { room: "P3", title: "Hóa đơn tháng 12 chưa thanh toán", detail: "2.622.000đ · quá hạn 2 ngày", tone: "red" as const },
  { room: "P5", title: "Hẹn thanh toán sau 3 ngày", detail: "1.994.000đ · đã ghi nhận du di", tone: "amber" as const },
  { room: "P2", title: "Đã khớp chuyển khoản", detail: "1.945.000đ · lúc 09:42 hôm nay", tone: "green" as const },
];
