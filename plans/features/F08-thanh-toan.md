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

## Cách làm – VietQR và đường dẫn xem hóa đơn (FR-ROOM-05, BR-05, BR-30) – chờ duyệt 21/12/2026
Nhánh: `feature/f08-vietqr`, tách từ `develop`. Webhook ngân hàng (FR-ROOM-07, MVP-2) và ghi vào sổ thu chi (BR-12 đã bỏ) **không** làm ở đây.

### Hiện trạng
- Bảng `invoices` đã có `transfer_code` (unique) và `public_token` (unique); `public_token` đã cấp khi gửi, `transfer_code` chưa cấp.
- Hộ đã có `bank_code`, `bank_account_no`, `bank_account_name` nhưng `bank_code` là **ô gõ tự do**, trong khi VietQR cần mã số ngân hàng (BIN).

### Hợp đồng API
1. `GET /api/v1/setup/banks` (đăng nhập): danh sách ngân hàng `[{code, name, bin}]`.
2. `GET /api/v1/billing/invoices/{id}/payment-info` (`require_household_member`): `{transfer_code, amount_due, bank: {name, account_no, account_name} | null, qr_svg: string | null, qr_missing: "no_bank" | "paid" | "not_sent" | null}`. Hóa đơn Nháp: 409; hộ khác: 404.
3. `GET /api/v1/public/invoices/{token}` (không đăng nhập): `{room_code, tenant_name, kind, status, due_date, lines, total, paid_amount, amount_due, bank, transfer_code, qr_svg}`. Token sai, hóa đơn Nháp hoặc đã hủy: cùng một lỗi 404. Không trả `household_id`, số điện thoại, ghi chú nội bộ.
4. Trang `/hoa-don/[token]` (ngoài khu đăng nhập) hiện nội dung mục 3. Ở màn Hóa đơn và Thu tiền thêm khung "VietQR", nút "Sao chép đường dẫn gửi người thuê" (Zalo gửi tay).

### Quyết định thiết kế
- **Mã chuyển khoản (BR-05):** cấp lúc gửi hóa đơn, dạng `<mã phòng chữ-số>T<MM><YY><4 ký tự ngẫu nhiên>`, ví dụ `P3T1126K7Q2`; chỉ chữ in hoa và số (ngân hàng bỏ dấu, nội dung ≤ 23 ký tự); ngẫu nhiên bỏ ký tự dễ nhầm (0/O, 1/I). Trùng thì thử lại tối đa 5 lần. Hóa đơn đã gửi từ trước chưa có mã thì cấp khi xem `payment-info` lần đầu.
- **Số tiền trong QR:** số còn nợ `total − paid_amount` tại lúc xem. Còn nợ ≤ 0 (đã thu đủ, hóa đơn âm) thì không có QR.
- **Hai cách tạo QR:** (A) tự dựng chuỗi VietQR chuẩn NAPAS/EMVCo trong máy chủ, vẽ SVG bằng thư viện `segno`; (B) dùng dịch vụ ảnh QR bên ngoài (img.vietqr.io): đơn giản nhưng gửi số tài khoản, số tiền, tên người ra ngoài. **Đề xuất A**, vì không để dữ liệu tiền rời hệ thống và không phụ thuộc mạng ngoài.
- **Ngân hàng:** thay ô gõ tự do bằng danh sách chọn (khoảng 20 ngân hàng phổ biến kèm BIN). Giá trị cũ không có trong danh sách thì không tạo QR và nhắc chọn lại; không đoán.
- Chuỗi QR dựng theo tag 00, 01 (động), 38 (GUI A000000727, BIN, số tài khoản, QRIBFTTA), 53 (704), 54 (số tiền), 58 (VN), 62/08 (nội dung), 63 (CRC16-CCITT).

### Tình huống lỗi báo trước
- Chưa cài tài khoản ngân hàng hoặc ngân hàng ngoài danh sách: vẫn hiện nội dung chuyển khoản, không có QR, ghi rõ lý do.
- Trả một phần rồi xem lại: QR đổi theo số còn nợ; người thuê mở trang cũ đã tải sẵn vẫn thấy số cũ (trang tải lại khi mở).
- Hóa đơn được điều chỉnh sau khi gửi: số còn nợ và QR cập nhật; mã chuyển khoản giữ nguyên.
- Hóa đơn bị hủy: đường dẫn trả 404 ngay.
- Bấm gửi hai lần, hoặc hai người gửi cùng lúc: mã chuyển khoản chỉ cấp một lần (khóa dòng, ràng buộc duy nhất).
- Đoán đường dẫn: token 43 ký tự ngẫu nhiên; mọi lỗi cùng một mã 404 và cùng nội dung, không lộ hóa đơn có tồn tại hay không. Thêm giới hạn số lần gọi mỗi IP cho đường công khai.
- Tên chủ tài khoản, tên người thuê có dấu: chỉ hiện chữ, không đưa vào chuỗi QR (nội dung QR chỉ là mã chuyển khoản không dấu).
- Giờ: không có tính toán theo ngày nên không rủi ro múi giờ; hạn đóng hiện theo ngày Việt Nam như hiện nay.

### File sẽ tạo hoặc sửa
- `backend/app/services/vietqr.py` (hàm thuần: dựng chuỗi, CRC16, danh sách ngân hàng) và `bank_catalog.py`.
- `backend/app/services/billing_service.py`: cấp `transfer_code` ở `_send`; `payment_info`.
- `backend/app/repositories/billing_repository.py`: tìm hóa đơn theo token (không lọc hộ, chỉ dùng cho đường công khai).
- `backend/app/routers/billing.py`, `routers/public_invoices.py` (mới), `routers/setup` (danh sách ngân hàng), `schemas/billing.py`.
- `backend/requirements.txt`: thêm `segno`.
- Không đổi bảng, không migration (cột đã có).
- Frontend: `features/billing/components/PaymentInfoBox.tsx`, trang `app/hoa-don/[token]/page.tsx`, `StepCycle.tsx` (chọn ngân hàng), `billing/api.ts`.

### Test
- Unit: CRC16 với vectơ chuẩn (`123456789` → `29B1`); chuỗi VietQR mẫu đúng độ dài từng tag; nội dung không dấu; số tiền không âm.
- Integration: mã chuyển khoản cấp một lần, không trùng; gửi trùng không đổi mã; QR đúng số còn nợ trước và sau khi thu một phần; hóa đơn thu đủ không có QR; thiếu ngân hàng không QR; token đúng xem được không cần đăng nhập; token sai, hóa đơn nháp, hóa đơn hủy cùng 404; hộ khác không xem `payment-info` (404); người chưa đăng nhập 401.
- Giao diện: kiểm tay 1440 và 390.

### Các bước
1. Hàm dựng VietQR, CRC, danh sách ngân hàng + unit test.
2. Cấp `transfer_code`, `payment-info`, đường công khai + test.
3. Chọn ngân hàng trong thiết lập.
4. Khung VietQR ở màn Hóa đơn, trang `/hoa-don/[token]`.
5. `/kiem-thu`, `/mo-pr`.

### Câu hỏi cần chốt
1. Thêm thư viện `segno` (vẽ QR, thuần Python, không gọi mạng) được không?
2. Danh sách ngân hàng: tôi sẽ đối chiếu mã BIN với nguồn công khai của NAPAS/VietQR trước khi ghi vào code; bạn cần ngân hàng nào ngoài các ngân hàng phổ biến (Vietcombank, Techcombank, MB, ACB, BIDV, VietinBank, Agribank, TPBank, VPBank, Sacombank…)?
3. Trang người thuê xem hóa đơn hiện **tên người thuê** và số tiền: đúng ý BR-30 chưa, hay chỉ hiện tên phòng?
4. Mã QR sinh ra tôi **không tự quét thử bằng app ngân hàng thật được**: bạn cần tự quét thử bằng tài khoản của bạn (số tiền nhỏ) trước khi dùng thật.
