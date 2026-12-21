# F08 – Thanh toán, VietQR, webhook

| | |
|---|---|
| Người làm | Tuấn |
| Nhánh | `feature/f08-thanh-toan` (tách từ `develop`, PR vào `develop`) |
| Đợt | 4 (xem `docs/PHAN-CONG.md` mục 3) |
| Trạng thái | Đang làm |
| Yêu cầu | FR-ROOM-05, 06, 07 |
| Quy tắc nghiệp vụ | BR-05 |
| Skill gợi ý | sotay-room-billing |

## Mục tiêu
Hóa đơn có mã VietQR, ghi nhận tiền mặt bằng nút Đã thu, tự khớp chuyển khoản qua webhook SePay/Casso.

## Công việc
Người làm tính năng tự tick trong PR của mình.

### Database
- [x] Migration 0009: payments (chống bấm 2 lần bằng idempotency_key; hủy thay vì xóa)
- [ ] Migration: bank_transactions (chống trùng giao dịch webhook)

### Backend
- [x] FR-ROOM-05 sinh VietQR đúng số tiền còn nợ và nội dung (`GET /billing/invoices/{id}/payment-info`), mã chuyển khoản cấp lúc gửi (BR-05), trang xem công khai `/hoa-don/[token]` (BR-30), chọn ngân hàng ở thiết lập
- [x] FR-ROOM-06 nút Đã thu (tiền mặt hoặc chuyển khoản tự xác nhận), thu một phần, hủy lần thu có lý do, trả lại cho hóa đơn âm
- [ ] FR-ROOM-07 webhook: xác thực chữ ký (NFR-04), khớp theo nội dung (BR-05), chống trùng
- [x] `payments_service.record` / `void`: tính lại `paid_amount` và trạng thái từ các lần thu còn hiệu lực (thay cho `apply_payment`)
- [ ] Gọi `expense_service.add_income_from_room_payment` khi đã thu
- [x] Ghi audit log thanh toán và hủy (NFR-07)

### Frontend
- [x] Màn thu tiền /chu-nha/thanh-toan: theo lầu, tên người thuê làm tiêu đề, nút Đã thu, lịch sử thu
- [ ] Hiện mã VietQR trên màn thu tiền (đã hiện ở chi tiết hóa đơn trang Hóa đơn; màn Thu tiền chưa)

### Test
- [x] Test thu đủ, thu thiếu, thu quá, bấm 2 lần, hóa đơn nháp, hủy, trả lại, quyền người nhà và hộ khác
- [ ] Test webhook đúng và sai chữ ký, giao dịch trùng
- [ ] Test khớp chuyển khoản sai số tiền hoặc sai nội dung

## Điểm nối với tính năng khác
Gọi F04 để ghi thu vào sổ; hóa đơn từ F07.

## Tiêu chí nghiệm thu (SRS mục 7)
- [ ] Chuyển khoản đúng nội dung và số tiền thì hóa đơn chuyển "Đã thanh toán" trong 1 phút

## Cách làm (17/12/2026, anh Tuấn duyệt)
Làm thu tiền mặt trước VietQR và webhook, gộp với FR-ROOM-01 của F07. Kế hoạch chi tiết và bảng tình huống lỗi: thư mục dự án `thu-tien-mat/ke-hoach.md`. `invoices.paid_amount` cùng dấu với tổng và không vượt tổng (ràng buộc mới ở 0009).

## Ghi chú
FR-ROOM-07 thuộc gói Tiện lợi, dùng `subscription_service.has_feature` (F11).
