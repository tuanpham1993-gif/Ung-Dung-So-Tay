// DỮ LIỆU MẪU cho bản demo trang quản trị. Tên hộ, tên người, số điện thoại đều là giả.
// Khi có API thật (Lợi – FR-ADM-01..10), thay các mảng này bằng lời gọi api() trong src/lib/api.ts.
import type { AdminLog, BankTransaction, Household, PlanPayment, PlanSettings } from "./types";

export const households: Household[] = [
  { id: "H01", name: "Nhà trọ Hoa Sứ", ownerName: "Nguyễn Văn An", ownerPhone: "0901 000 101", rooms: 10, plan: "tien_loi", status: "tra_phi", expiresOn: "2027-03-02", createdOn: "2026-08-20", accountStatus: "hoat_dong" },
  { id: "H02", name: "Dãy trọ Bình Minh", ownerName: "Trần Thị Bích", ownerPhone: "0901 000 102", rooms: 12, plan: "nha_lon", status: "tra_phi", expiresOn: "2026-12-19", createdOn: "2026-08-25", accountStatus: "hoat_dong" },
  { id: "H03", name: "Nhà Cô Ba", ownerName: "Lê Thị Ba", ownerPhone: "0901 000 103", rooms: 6, plan: "tien_loi", status: "dung_thu", expiresOn: "2026-12-24", createdOn: "2026-11-24", accountStatus: "hoat_dong" },
  { id: "H04", name: "Khu trọ Phú Lợi", ownerName: "Phạm Minh Đức", ownerPhone: "0901 000 104", rooms: 14, plan: "nha_lon", status: "tra_phi", expiresOn: "2027-06-10", createdOn: "2026-09-05", accountStatus: "hoat_dong" },
  { id: "H05", name: "Nhà trọ An Khang", ownerName: "Võ Thị Hạnh", ownerPhone: "0901 000 105", rooms: 8, plan: "tien_loi", status: "an_han", expiresOn: "2026-12-10", createdOn: "2026-09-10", accountStatus: "hoat_dong" },
  { id: "H06", name: "Phòng trọ Minh Châu", ownerName: "Đặng Văn Châu", ownerPhone: "0901 000 106", rooms: 5, plan: "mien_phi", status: "mien_phi", expiresOn: null, createdOn: "2026-09-18", accountStatus: "hoat_dong" },
  { id: "H07", name: "Nhà mẫu (4 lầu, 10 phòng)", ownerName: "Chủ nhà mẫu", ownerPhone: "0901 000 107", rooms: 10, plan: "tien_loi", status: "dung_thu", expiresOn: "2027-01-05", createdOn: "2026-12-06", accountStatus: "hoat_dong" },
  { id: "H08", name: "Trọ Sinh Viên Hưng Phát", ownerName: "Bùi Quốc Hưng", ownerPhone: "0901 000 108", rooms: 9, plan: "tien_loi", status: "tra_phi", expiresOn: "2026-12-20", createdOn: "2026-09-20", accountStatus: "hoat_dong" },
  { id: "H09", name: "Nhà trọ Thanh Tâm", ownerName: "Hồ Thanh Tâm", ownerPhone: "0901 000 109", rooms: 4, plan: "mien_phi", status: "mien_phi", expiresOn: null, createdOn: "2026-10-02", accountStatus: "bi_khoa" },
];

export const planPayments: PlanPayment[] = [
  { id: "P01", householdId: "H01", paidOn: "2026-09-02", plan: "tien_loi", months: 6, amount: 189_000, method: "chuyen_khoan" },
  { id: "P02", householdId: "H02", paidOn: "2026-09-19", plan: "nha_lon", months: 3, amount: 199_000, method: "chuyen_khoan" },
  { id: "P03", householdId: "H04", paidOn: "2026-10-05", plan: "nha_lon", months: 1, amount: 79_000, method: "chuyen_khoan" },
  { id: "P04", householdId: "H05", paidOn: "2026-10-10", plan: "tien_loi", months: 1, amount: 39_000, method: "tien_mat", note: "Trả tiền mặt, kích hoạt tay" },
  { id: "P05", householdId: "H08", paidOn: "2026-10-20", plan: "tien_loi", months: 1, amount: 39_000, method: "chuyen_khoan" },
  { id: "P06", householdId: "H04", paidOn: "2026-11-10", plan: "nha_lon", months: 6, amount: 379_000, method: "chuyen_khoan" },
  { id: "P07", householdId: "H05", paidOn: "2026-11-10", plan: "tien_loi", months: 1, amount: 39_000, method: "chuyen_khoan" },
  { id: "P08", householdId: "H08", paidOn: "2026-11-20", plan: "tien_loi", months: 1, amount: 39_000, method: "chuyen_khoan" },
  { id: "P09", householdId: "H02", paidOn: "2026-11-19", plan: "nha_lon", months: 1, amount: 79_000, method: "chuyen_khoan" },
  { id: "P10", householdId: "H01", paidOn: "2026-12-02", plan: "tien_loi", months: 3, amount: 99_000, method: "chuyen_khoan" },
];

export const bankTransactions: BankTransaction[] = [
  { id: "T01", receivedAt: "2026-12-02T09:12:00", amount: 99_000, content: "ST H01 TL3", matchedHouseholdId: "H01" },
  { id: "T02", receivedAt: "2026-11-20T20:05:00", amount: 39_000, content: "ST H08 TL1", matchedHouseholdId: "H08" },
  { id: "T03", receivedAt: "2026-12-11T07:40:00", amount: 99_000, content: "chuyen tien goi so tay nha an khang", matchedHouseholdId: null },
  { id: "T04", receivedAt: "2026-12-13T18:22:00", amount: 79_000, content: "ST H2 NL1", matchedHouseholdId: null },
];

export const planSettings: PlanSettings = {
  trialDays: 30,
  graceDays: 7,
  roomLimit: { mien_phi: 10, tien_loi: 10, nha_lon: null },
  prices: [
    { plan: "tien_loi", months: 1, price: 39_000 },
    { plan: "tien_loi", months: 3, price: 99_000 },
    { plan: "tien_loi", months: 6, price: 189_000 },
    { plan: "tien_loi", months: 12, price: 349_000 },
    { plan: "nha_lon", months: 1, price: 79_000 },
    { plan: "nha_lon", months: 3, price: 199_000 },
    { plan: "nha_lon", months: 6, price: 379_000 },
    { plan: "nha_lon", months: 12, price: 699_000 },
  ],
};

export const adminLogs: AdminLog[] = [
  { id: "L01", at: "2026-10-10T10:15:00", actor: "Quản trị", action: "Kích hoạt tay gói Tiện lợi 1 tháng", householdId: "H05", reason: "Chủ nhà trả tiền mặt 39.000đ" },
  { id: "L02", at: "2026-11-03T14:30:00", actor: "Quản trị", action: "Khóa tài khoản chủ nhà", householdId: "H09", reason: "Dùng app gửi tin quảng cáo cho người thuê nhà khác" },
  { id: "L03", at: "2026-11-21T08:05:00", actor: "Quản trị", action: "Đặt lại mật khẩu chủ nhà", householdId: "H03", reason: "Chủ nhà gọi điện báo quên mật khẩu" },
];
