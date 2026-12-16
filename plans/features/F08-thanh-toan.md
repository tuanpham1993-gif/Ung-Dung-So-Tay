# F08 – Thanh toán, VietQR, webhook

| | |
|---|---|
| Người làm | Tuấn |
| Nhánh | `feature/f08-thanh-toan` (tách từ `develop`, PR vào `develop`) |
| Đợt | 4 (xem `docs/PHAN-CONG.md` mục 3) |
| Trạng thái | Chưa bắt đầu |
| Yêu cầu | FR-ROOM-05, 06, 07 |
| Quy tắc nghiệp vụ | BR-05 |
| Skill gợi ý | sotay-room-billing |

## Mục tiêu
Hóa đơn có mã VietQR, ghi nhận tiền mặt bằng nút Đã thu, tự khớp chuyển khoản qua webhook SePay/Casso.

## Công việc
Người làm tính năng tự tick trong PR của mình.

### Database
- [ ] Migration: payments, bank_transactions (chống trùng giao dịch)

### Backend
- [ ] FR-ROOM-05 sinh VietQR đúng số tiền và nội dung; `get_invoice_for_qr`
- [ ] FR-ROOM-06 nút Đã thu (tiền mặt)
- [ ] FR-ROOM-07 webhook: xác thực chữ ký (NFR-04), khớp theo nội dung (BR-05), chống trùng
- [ ] `billing_service.apply_payment(invoice_id, amount, method)`
- [ ] Gọi `expense_service.add_income_from_room_payment` khi đã thu
- [ ] Ghi audit log thanh toán (NFR-07)

### Frontend
- [ ] Màn thu tiền /chu-nha/thanh-toan, hiện QR và nút Đã thu

### Test
- [ ] Test webhook đúng và sai chữ ký, giao dịch trùng
- [ ] Test khớp chuyển khoản sai số tiền hoặc sai nội dung

## Điểm nối với tính năng khác
Gọi F04 để ghi thu vào sổ; hóa đơn từ F07.

## Tiêu chí nghiệm thu (SRS mục 7)
- [ ] Chuyển khoản đúng nội dung và số tiền thì hóa đơn chuyển "Đã thanh toán" trong 1 phút

## Ghi chú
FR-ROOM-07 thuộc gói Tiện lợi, dùng `subscription_service.has_feature` (F11).
