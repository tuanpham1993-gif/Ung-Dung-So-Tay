# Phân công nhóm – Sổ tay tài chính gia đình

Nhóm 2 người: **Tuấn** và **Lợi**. Chia theo **tính năng**: mỗi người làm trọn từng tính năng, gồm bảng dữ liệu, migration, API (router → service → repository), test và màn hình giao diện. Hai người cùng làm cả backend lẫn frontend.

## 1. Ai làm gì

### Tuấn – "Nhà, người ở và sổ chi tiêu"

| Tính năng | Yêu cầu | Gồm |
|---|---|---|
| Tài khoản và phân quyền | FR-AUTH-01..05, SRS mục 4 | Bảng users, memberships; đăng ký/đăng nhập/đổi mật khẩu; cấp tài khoản phòng; `api/deps.py`; màn đăng nhập, đổi mật khẩu, quản lý thành viên |
| Thiết lập nhà | FR-SET-01..09 | Bảng households, buildings, floors, rooms, fee_templates, room_fees, fee_price_history, meters, meter_rooms, vehicle_types, billing_periods; API và 5 màn hình thiết lập |
| Người thuê, trả phòng, hoàn cọc, du di | FR-ROOM-02, 09 | Bảng tenancies, tenancy_vehicles; vào ở, báo trả, trả phòng, hoàn cọc, du di; màn hình tương ứng |
| Sổ chi tiêu (hộ và người thuê) | FR-EXP-01..04 | Bảng expense_books, categories, transactions; API và màn hình |
| Báo cáo, xuất Excel | FR-REP-01..02 | API xuất file và màn hình báo cáo |
| Dữ liệu nhà mẫu (seed) | SRS mục 7 | Nhà mẫu 10 phòng và một nhà khác hẳn để thử khung chung |

### Lợi – "Hóa đơn, thu tiền và người thuê"

| Tính năng | Yêu cầu | Gồm |
|---|---|---|
| Hóa đơn tháng | FR-ROOM-01, 03, 04, 11 | Bảng meter_readings, utility_bills, invoices, invoice_lines; nhập chỉ số, hóa đơn điện lực, công thức tính tiền, tạo/gửi hóa đơn; màn hình tương ứng |
| Thanh toán | FR-ROOM-05..07 | Bảng payments, bank_transactions; VietQR, nút "Đã thu", webhook SePay/Casso; màn hình thu tiền |
| Trang người thuê | FR-TEN-01..04 | Xem hóa đơn, quét QR, lịch sử; màn hình riêng cho người thuê |
| Thông báo, nhắc nợ | FR-ROOM-08 | Bảng notifications; nhắc gửi hóa đơn, nhắc nợ, nhắc nhập hóa đơn điện lực |
| Gói, dùng thử, trang quản trị | FR-SUB-01..05 | Bảng subscriptions, subscription_payments; `has_feature`; trang quản trị hệ thống |
| Khung giao diện dùng chung và hạ tầng | NFR-02, 03, 06, 09 | PWA, bộ nút/ô nhập chữ to dùng chung; Docker, CI, sao lưu, triển khai |

Ghi chú:
- `audit_logs` do người viết tính năng ghi vào khi thao tác trên dữ liệu của mình (hóa đơn, thanh toán, phân quyền, hoàn cọc, du di). Bảng này do Tuấn tạo trong migration nền.
- Tuấn viết BA/SRS và nắm quy tắc BR-xx nên giữ công thức tiền ở phần thiết lập và trả phòng; Lợi cài công thức hóa đơn theo đúng BR-xx và test nghiệm thu P3 = 3.692.000đ.

## 2. Điểm nối giữa hai người

Thống nhất tên hàm trước, mỗi người code phía mình. Trong lúc chờ, bên gọi dùng hàm giả trả dữ liệu mẫu.

| Bên cung cấp | Hàm / API | Bên dùng | Dùng để |
|---|---|---|---|
| Tuấn | `get_current_user`, `require_household_member`, `require_can_edit`, `require_room_access`, `require_system_admin` | Lợi | Gắn quyền cho mọi API của Lợi |
| Tuấn | Model và repository: households, rooms, fee_templates, meters, billing_periods, tenancies | Lợi | Lấy cấu hình nhà, bảng phí, đồng hồ, lượt thuê để tính hóa đơn |
| Tuấn | `tenancy_service.get_active_tenancy(room_id)`, `get_tenancy_for_period(room_id, period)` | Lợi | Số người, xe, số ngày ở để tính theo ngày (BR-xx về tính theo ngày) |
| Lợi | `billing_service.create_final_invoice(tenancy_id)` | Tuấn | Tạo hóa đơn cuối kỳ khi trả phòng |
| Lợi | `billing_service.get_outstanding_by_tenancy(tenancy_id)` | Tuấn | Biết nợ còn lại khi tính hoàn cọc |
| Lợi | `billing_service.apply_payment(invoice_id, amount, method)`, `get_invoice_for_qr(invoice_id)` | Lợi (nội bộ) | Webhook và nút "Đã thu" |
| Tuấn | `expense_service.add_income_from_room_payment(payment)` | Lợi | Tiền phòng đã thu tự vào sổ chi tiêu (BR-12) |
| Lợi | `notification_service.send(user_id, type, content)` | Tuấn | Gửi nhắc cho người dùng |
| Lợi | `subscription_service.has_feature(household_id, feature)` | Tuấn | Bật/tắt tính năng theo gói |

## 3. Kế hoạch theo đợt (mỗi đợt 2 tuần)

| Đợt | Tuấn | Lợi | Kết quả cuối đợt |
|---|---|---|---|
| 0 (3 ngày, cả hai) | Đọc BA/SRS, chạy `docker compose up` | Cài môi trường, chạy được frontend | Hai máy chạy được khung dự án |
| 1 | Migration nền (households, users, memberships, audit_logs); đăng ký/đăng nhập, phân quyền, màn đăng nhập | Khung giao diện PWA, bộ thành phần dùng chung; CI chạy test | Đăng nhập được trên điện thoại |
| 2 | Thiết lập nhà (API + 5 màn hình); seed nhà mẫu | Gói, dùng thử, `has_feature`; migration bảng hóa đơn và thanh toán | Tạo được nhà mẫu 10 phòng |
| 3 | Người thuê, vào ở, báo trả phòng; sổ chi tiêu | Nhập chỉ số, hóa đơn điện lực, công thức, tạo/gửi hóa đơn | P3 ra đúng 3.692.000đ |
| 4 | Trả phòng, hoàn cọc, du di; báo cáo, xuất Excel | VietQR, "Đã thu", webhook, trang người thuê, thông báo | Đủ MVP |
| 5 (cả hai) | Chạy toàn bộ tiêu chí nghiệm thu SRS mục 7, sửa lỗi; Lợi thêm triển khai thử, trang quản trị | | Sẵn sàng dùng thật |

Sau đợt 5: nhà mình chạy song song app và sổ tay trong 2 kỳ thu tiền, cuối mỗi tháng so từng hóa đơn.

## 4. Quy trình làm việc với Git

- Nhánh `main` luôn chạy được. Không ai đẩy thẳng lên `main` hoặc `develop`; `develop` là nhánh gộp chung.
- Mỗi tính năng, mỗi phần việc một nhánh riêng, tách từ `develop`, tên `feature/fNN-ten-ngan` theo mã trong `plans/plan.md`, ví dụ `feature/f02-thiet-lap-nha`, `feature/f07-hoa-don-thang`. Việc ngoài danh sách tính năng dùng `docs/...` hoặc `fix/...`. Kế hoạch từng tính năng: `plans/features/`.
- Xong việc thì mở Pull Request **vào `develop`**; **người còn lại review** rồi mới gộp. CI phải xanh. Tick các việc đã xong trong `plans/features/` ngay trong PR đó. Chỉ khi nghiệm thu xong mọi thứ mới mở PR từ `develop` vào `main`.
- **Migration Alembic:** mỗi người tạo migration cho bảng của tính năng mình. Để không bị hai đầu migration cùng lúc: kéo `develop` mới nhất trước khi tạo, đặt `down_revision` là đầu hiện tại của `develop`, và gộp PR migration sớm. Nếu hai đầu xảy ra, người gộp sau chạy `alembic merge`. Không sửa migration đã gộp vào `develop`.
- Cần đổi bảng của người kia thì nhắn người đó, không tự sửa.
- Tin nhắn commit: `feat: ...`, `fix: ...`, `test: ...`, `docs: ...`, có mã yêu cầu nếu có (ví dụ `feat(FR-ROOM-04): tạo hóa đơn tháng`).
- Họp ngắn 15 phút hai lần mỗi tuần: đã làm gì, sắp làm gì, đang vướng gì.

## 5. Khi dùng Claude để viết code

- Mở dự án bằng Claude Code tại thư mục gốc; Claude sẽ đọc `CLAUDE.md`.
- Gọi đúng skill theo phần việc: `sotay-database-schema`, `sotay-auth-permission`, `sotay-room-billing`.
- Luôn yêu cầu Claude viết test kèm theo cho phần tính tiền, và tự đọc lại code trước khi mở Pull Request.
