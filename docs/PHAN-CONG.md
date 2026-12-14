# Phân công nhóm – Sổ tay tài chính gia đình

Nhóm 2 người: **Tuấn** và **Lợi**. Mỗi người làm trọn một số module, từ backend đến giao diện, để hai người ít sửa chung một file.

## 1. Ai làm gì

| Module | Tuấn | Lợi | Yêu cầu |
|---|:-:|:-:|---|
| Thiết kế database, migration Alembic, ERD | ✔ | | SRS mục 5 |
| Đăng nhập, tài khoản, phân quyền (API + dependency trong `api/deps.py`) | ✔ | | FR-AUTH-01..05, mục 4 |
| Thiết lập nhà: dãy, lầu, phòng, bảng phí, đồng hồ, loại xe, chu kỳ | ✔ | | FR-SET-01..09 |
| Hóa đơn: chỉ số, hóa đơn điện lực, công thức, tạo/gửi hóa đơn | ✔ | | FR-ROOM-01, 03, 04, 11 |
| Người thuê, trả phòng, hoàn cọc, du di | ✔ | | FR-ROOM-02, 09 |
| Dữ liệu nhà mẫu (seed) | ✔ | | SRS mục 7 |
| Khung giao diện PWA, bộ thành phần dùng chung, màn đăng nhập/đổi mật khẩu | | ✔ | NFR-02, NFR-03 |
| Thanh toán: VietQR, nút "Đã thu", webhook SePay/Casso | | ✔ | FR-ROOM-05..07 |
| Trang người thuê | | ✔ | FR-TEN-01..04 |
| Sổ chi tiêu (hộ và người thuê) | | ✔ | FR-EXP-01..04 |
| Gói, dùng thử, trang quản trị | | ✔ | FR-SUB-01..05 |
| Thông báo, nhắc nợ, nhắc nhập hóa đơn điện lực | | ✔ | FR-ROOM-08 |
| Xuất Excel, báo cáo | | ✔ | FR-REP-01..02 |
| Docker, CI, sao lưu, triển khai | | ✔ | NFR-06, NFR-09 |

Tuấn giữ phần lõi tiền và dữ liệu, vì Tuấn viết BA/SRS và nắm quy tắc BR-xx. Lợi giữ giao diện chung và các module xoay quanh tiền đã thu.

## 2. Điểm nối giữa hai người

Thống nhất tên hàm trước, mỗi người code phía mình. Trong lúc chờ, bên gọi dùng hàm giả trả dữ liệu mẫu.

| Bên cung cấp | Hàm / API | Bên dùng | Dùng để |
|---|---|---|---|
| Tuấn | `get_current_user`, `require_household_member`, `require_can_edit`, `require_room_access`, `require_system_admin` | Lợi | Gắn quyền cho mọi API của Lợi |
| Tuấn | Model + migration của mọi bảng | Lợi | Lợi cần bảng mới thì gửi Tuấn mô tả, Tuấn viết migration |
| Tuấn | `billing_service.apply_payment(invoice_id, amount, method)` | Lợi | Webhook và nút "Đã thu" cập nhật trạng thái hóa đơn (BR-04) |
| Tuấn | `billing_service.get_invoice_for_qr(invoice_id)` | Lợi | Lấy số tiền còn phải trả và nội dung chuyển khoản |
| Lợi | `expense_service.add_income_from_room_payment(payment)` | Tuấn | Tiền phòng đã thu tự vào sổ chi tiêu (BR-12) |
| Lợi | `notification_service.send(user_id, type, content)` | Tuấn | Nhắc gửi hóa đơn, nhắc nhập hóa đơn điện lực |
| Lợi | `subscription_service.has_feature(household_id, feature)` | Tuấn | Bật/tắt tính năng theo gói (ví dụ tự khớp chuyển khoản) |

## 3. Kế hoạch theo đợt (mỗi đợt 2 tuần)

| Đợt | Tuấn | Lợi | Kết quả cuối đợt |
|---|---|---|---|
| 0 (3 ngày, cả hai) | Tạo repo GitHub, đọc BA/SRS, chạy `docker compose up` | Cài môi trường, chạy được frontend | Hai máy chạy được khung dự án |
| 1 | Database + migration đầu tiên; API đăng ký/đăng nhập; dependency phân quyền | Khung giao diện, bộ nút/ô nhập chữ to, màn đăng nhập, PWA; CI chạy test | Đăng nhập được trên điện thoại |
| 2 | Thiết lập nhà (API + 5 màn hình); seed nhà mẫu | Sổ chi tiêu; dùng thử 1 tháng; `has_feature` | Tạo được nhà mẫu 10 phòng |
| 3 | Công thức hóa đơn (bỏ skip test nghiệm thu), nhập chỉ số, tạo/gửi hóa đơn | VietQR, "Đã thu", webhook, trang người thuê | P3 ra đúng 3.692.000đ, người thuê quét QR trả được |
| 4 | Trả phòng, hoàn cọc, du di; tiền điện theo hóa đơn điện lực | Thông báo, xuất Excel, trang quản trị, triển khai thử | Đủ MVP |
| 5 (cả hai) | Chạy toàn bộ tiêu chí nghiệm thu SRS mục 7, sửa lỗi | | Sẵn sàng dùng thật |

Sau đợt 5: nhà mình chạy song song app và sổ tay trong 2 kỳ thu tiền, cuối mỗi tháng so từng hóa đơn.

## 4. Quy trình làm việc với Git

- Nhánh `main` luôn chạy được. Không ai đẩy thẳng lên `main`.
- Mỗi việc một nhánh: `feature/<ten>-<viec>`, ví dụ `feature/tuan-hoa-don`, `feature/loi-vietqr`.
- Xong việc thì mở Pull Request; **người còn lại review** rồi mới gộp. CI phải xanh.
- **Chỉ Tuấn tạo migration Alembic**, để không bị hai migration cùng lúc. Lợi cần đổi bảng thì nhắn Tuấn.
- Tin nhắn commit: `feat: ...`, `fix: ...`, `test: ...`, `docs: ...`, có mã yêu cầu nếu có (ví dụ `feat(FR-ROOM-04): tạo hóa đơn tháng`).
- Họp ngắn 15 phút hai lần mỗi tuần: đã làm gì, sắp làm gì, đang vướng gì.

## 5. Khi dùng Claude để viết code

- Mở dự án bằng Claude Code tại thư mục gốc; Claude sẽ đọc `CLAUDE.md`.
- Gọi đúng skill theo phần việc: `sotay-database-schema`, `sotay-auth-permission`, `sotay-room-billing`.
- Luôn yêu cầu Claude viết test kèm theo cho phần tính tiền, và tự đọc lại code trước khi mở Pull Request.
