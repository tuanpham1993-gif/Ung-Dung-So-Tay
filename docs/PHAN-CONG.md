# Phân công và thứ tự làm – Sổ tay tài chính gia đình

Từ 16/12/2026 dự án do **một người làm: Tuấn** (trước đây nhóm 2 người Tuấn và Lợi; phần của Lợi chuyển hết cho Tuấn).
Làm theo **tính năng**: mỗi tính năng làm trọn gói gồm bảng dữ liệu, migration, API (router → service → repository), test và màn hình.
Danh sách 14 tính năng và trạng thái: `plans/plan.md`. Việc chi tiết: `plans/features/`.

## 1. Thứ tự làm

Làm theo thứ tự phụ thuộc. Mỗi đợt khoảng 2 tuần, xong đợt nào mới sang đợt sau.

| Đợt | Tính năng | Kết quả cuối đợt |
|---|---|---|
| 1 (đã qua) | F01 tài khoản, phân quyền; F13 khung giao diện (một phần) | Đăng nhập được trên điện thoại |
| 2 (đã qua) | F02 thiết lập nhà; F06 seed nhà mẫu (một phần) | Tạo được nhà mẫu 10 phòng |
| 3 | F03 người thuê, vào ở (làm nốt); F07 hóa đơn tháng | P3 ra đúng 3.692.000đ |
| 4 | F08 thanh toán, VietQR, webhook; F04 sổ chi tiêu | Thu tiền được, tiền phòng tự vào sổ chi tiêu |
| 5 | F03 trả phòng, hoàn cọc, du di; F09 trang người thuê; F10 thông báo | Đủ MVP |
| 6 | F05 báo cáo, Excel; F11 gói, dùng thử; F12 trang quản trị; F14 triển khai, sao lưu | Chạy hết tiêu chí nghiệm thu SRS mục 7 |

F13 (giao diện dùng chung) và F14 (Docker, CI) làm dần trong mọi đợt.
Sau đợt 6: nhà mình chạy song song app và sổ tay trong 2 kỳ thu tiền, cuối mỗi tháng so từng hóa đơn.

## 2. Điểm nối giữa các tính năng

Khi làm tính năng sau mà tính năng trước chưa xong, dùng hàm giả trả dữ liệu mẫu với đúng tên hàm dưới đây, rồi thay bằng hàm thật.

| Tính năng cung cấp | Hàm / API | Tính năng dùng | Dùng để |
|---|---|---|---|
| F01 | `get_current_user`, `require_household_member`, `require_can_edit`, `require_room_access`, `require_system_admin` | Mọi tính năng | Gắn quyền cho mọi API |
| F02 | Model và repository: households, rooms, fee_templates, meters, billing_periods | F03, F07 | Cấu hình nhà, bảng phí, đồng hồ |
| F03 | `tenancy_service.get_active_tenancy(room_id)`, `get_tenancy_for_period(room_id, period)` | F07 | Số người, xe, số ngày ở để tính theo ngày |
| F07 | `billing_service.create_final_invoice(tenancy_id)`, `get_outstanding_by_tenancy(tenancy_id)` | F03 | Hóa đơn cuối kỳ và nợ còn lại khi trả phòng, hoàn cọc |
| F07 | `billing_service.apply_payment(invoice_id, amount, method)`, `get_invoice_for_qr(invoice_id)` | F08 | Webhook và nút "Đã thu" |
| F04 | `expense_service.add_income_from_room_payment(payment)` | F08 | Tiền phòng đã thu tự vào sổ chi tiêu (BR-12) |
| F10 | `notification_service.send(user_id, type, content)` | F03, F07, F08 | Gửi nhắc cho người dùng |
| F11 | `subscription_service.has_feature(household_id, feature)` | F04, F05, F08 | Bật/tắt tính năng theo gói |

`audit_logs` (tạo ở migration nền): tính năng nào thao tác trên hóa đơn, thanh toán, phân quyền, hoàn cọc, du di thì ghi vào.

## 3. Quy trình làm việc với Git

Quy tắc đầy đủ ở `AGENTS.md`. Tóm tắt:
- `main` luôn chạy được; `develop` là nhánh gộp. Không đẩy thẳng lên hai nhánh này.
- Mỗi phần việc một nhánh tách từ `develop`: `feature/fNN-ten-ngan`, `fix/...`, `docs/...`, `chore/...`. Gộp nhánh trước rồi mới tách nhánh sau, không xếp chồng nhánh.
- Xong việc: mở Pull Request vào `develop`. Vì làm một mình, bước review do subagent `reviewer` của Claude (skill `/mo-pr`) và CI đảm nhận; CI phải xanh mới gộp. Tick việc đã xong trong `plans/features/` ngay trong PR đó.
- Migration: tạo từ `develop` mới nhất, `down_revision` là đầu hiện tại của `develop`; không sửa migration đã gộp vào `develop`.
- Commit: `feat(FNN): ...`, `fix: ...`, `test: ...`, `docs: ...`, `chore: ...`, có mã FR/BR nếu có.
- Chỉ mở PR `develop` → `main` khi nghiệm thu xong.

## 4. Khi dùng Claude để viết code
- Mở dự án bằng Claude Code (VS Code hoặc terminal) ở thư mục gốc; Claude đọc `CLAUDE.md` và `AGENTS.md`.
- Bắt đầu tính năng: `/lap-plan FNN`, đọc và duyệt kế hoạch. Xong phần việc: `/mo-pr`.
- Skill theo phần việc: `sotay-database-schema`, `sotay-auth-permission`, `sotay-room-billing`.
