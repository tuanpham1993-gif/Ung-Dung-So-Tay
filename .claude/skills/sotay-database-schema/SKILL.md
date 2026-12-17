---
name: "sotay-database-schema"
description: "Thiết kế, kiểm tra và triển khai database cho dự án Sổ tay tài chính gia đình (PostgreSQL, SQLAlchemy, Alembic). Dùng khi tạo hoặc sửa bảng, model, migration, index, ràng buộc của dự án này."
---

# Database — Sổ tay tài chính gia đình (theo BA/SRS bản 1.1)

**Tài liệu:**
- `docs/SRS.md` mục 5 (bảng thực thể; cột "1.1" đánh dấu mới/đổi), `docs/BA.md` mục 5 (BR-01..BR-41; BR-12 đã bỏ).
- `docs/THAY-DOI-1.1.md` mục 4: việc sửa code.
- Luật chung: `AGENTS.md`. `AGENTS.md` được ưu tiên hơn skill này nếu hai bên khác nhau.

## Trước khi thay đổi
1. Đọc SRS mục 5 và BR liên quan.
2. Đọc model và migration hiện có.
   - Không tạo bảng, trường hoặc quan hệ nào không có căn cứ từ SRS, BA hoặc code hiện tại.
   - Chỗ code đang lệch bản 1.1 thì sửa bằng migration mới, không sửa migration đã áp dụng.
3. Mỗi thay đổi phải giải thích: lý do, căn cứ (mã FR/BR), phụ thuộc, tác động tới API và dữ liệu cũ (cách chuyển dữ liệu).

## Nguyên tắc gốc
- **Khung chung:** mỗi hộ tự khai báo cấu trúc nhà, đồng hồ, bảng phí, loại xe, giá đền, cài đặt trả phòng. Không seed cứng giá trị của nhà nào vào migration. Nhà mẫu chỉ nằm trong dữ liệu seed dành cho demo và kiểm thử.
- **Multi-tenant:** mọi bảng nghiệp vụ nhà trọ có `household_id` (FK, NOT NULL, có index). Ngoại lệ:
  - `users`;
  - sổ thu chi (gắn `owner_user_id`);
  - bảng hệ thống của quản trị.
- **Tiền:** luôn `BIGINT` theo đơn vị đồng. Cấm FLOAT, REAL và NUMERIC có phần thập phân cho tiền. Tỉ lệ và phần trăm lưu số nguyên (ví dụ phần vạn, hoặc % nguyên).
- **Chỉ số:** số nguyên không âm.
- **Thời gian:** `TIMESTAMPTZ`; ngày vào, ngày ra, ngày chốt dùng `DATE`. Mọi bảng có `created_at`, `updated_at`.
- **Không xóa cứng** hóa đơn, thanh toán, lượt thuê, giao dịch, nhật ký giá đền, bản cam kết. Không bao giờ xóa dữ liệu khi hết gói.
- **Migration:** chỉ qua Alembic, có `downgrade()`; không sửa migration đã áp dụng.

## Thực thể (SRS mục 5)
**Có từ bản 1.0:**
households, users, memberships, buildings, floors, rooms, tenancies, vehicle_types, tenancy_vehicles, fee_templates, room_fees, fee_price_history, billing_periods, meters, meter_rooms, utility_bills, meter_readings, invoices, invoice_lines, payments, bank_transactions, expense_books, categories, transactions, subscriptions, subscription_payments, plans, notifications, audit_logs.

**Mới ở bản 1.1:**
tenancy_balances, handover_items, handover_agreements, damage_prices, damage_price_locks, damage_price_changes, damage_price_proposals, daily_summaries, meter_photos (MVP-2), password_reset_codes (MVP-2).

## Ràng buộc theo nghiệp vụ
- **`households`**
  - Có: `due_days` (hạn đóng = số ngày sau khi gửi), ngày chốt (NULL cho tới lần chốt đầu, BR-27), `rounding_mode` ∈ {none, total, line}, `notice_days`, `min_stay_months`, `prepaid_refund_mode` ∈ {refund_by_days, no_refund}, `checkout_cleaning_fee`, cách xử lý chênh lệch điện, tài khoản nhận tiền.
  - **Bỏ "kiểu thu"** (trả trước / trả sau): tiền phòng luôn thu trước, điện nước thu sau.
  - **Bỏ hạn đóng theo ngày trong tháng.**
- **`users`**
  - Đăng nhập bằng số điện thoại (UNIQUE); email không bắt buộc; `theme`, `effects_on`.
  - **Bỏ `birth_date`, `gender`.**
  - Quyền quản trị hệ thống lưu riêng (`is_system_admin`) trên một tài khoản riêng, không phải role trong hộ.
- **Cấu trúc nhà:** households → buildings (tùy chọn) → floors (tùy chọn) → rooms.
  - `rooms.building_id`, `rooms.floor_id` cho phép NULL.
  - `rooms.type` ∈ {rental, family, vacant, inactive}.
- **`memberships`**
  - UNIQUE (user_id, household_id); `role` ∈ {owner, family}.
  - Quyền chi tiết của người nhà: xem (luôn có), thu tiền, nhập chỉ số, lập và gửi hóa đơn, nhận người và trả phòng.
  - Giá đền: chỉ owner sửa (BR-33).
- **`tenancies`**
  - Mỗi lượt thuê một bản ghi; tối đa một lượt đang hiệu lực mỗi phòng (partial unique index trên `room_id` WHERE `end_date IS NULL`).
  - Trường: số người, ngày vào, `term_months` (NULL = chưa xác định), `notice_type` ∈ {notified, not_notified}, `notice_date`, ngày ra, tiền cọc, `penalty_percent` ∈ {0, 20, 50, 100}, `penalty_reason`, kết quả tất toán, `checkout_person`, `settled_by`.
  - CHECK: `penalty_percent` ∈ {20, 50} thì `penalty_reason` NOT NULL.
- **`tenancy_balances`:** số dư do trả thừa, trừ vào hóa đơn sau (BR-04).
- **Xe:** `vehicle_types` (hộ, tên loại, giá/tháng); `tenancy_vehicles` (lượt thuê, loại xe, biển số tùy chọn, ngày bắt đầu/kết thúc).
- **`fee_templates.calc_method`** ∈ {meter, utility_bill_split, per_person, per_room, per_vehicle, fixed, on_checkout}.
  - Có phạm vi áp dụng và cờ `prorate`.
  - **Tiền cọc không phải fee_template** (chỉ lưu ở tenancies).
- **`room_fees`:** UNIQUE (room_id, fee_template_id) (BR-02).
- **`fee_price_history`:** đơn giá + tháng áp dụng; giá áp dụng = bản ghi mới nhất có hiệu lực (BR-17).
- **`billing_periods`** = **tháng lịch** (tiền phòng): UNIQUE (household_id, year, month).
- **`meters`:** loại, kiểu (riêng/chung), cách chia, cách tính giá, `serial`. `meter_rooms`: UNIQUE (meter_id, room_id), tỉ lệ.
- **`meter_readings`** gắn với **ngày chốt** (kỳ chốt số), không gắn tháng tiền phòng.
  - Chỉ số cũ/mới. Khi mới < cũ thì bắt buộc `replacement_reason` và `new_meter_start` (BR-01).
  - Có người nhập và lịch sử sửa.
  - Lần chốt bị bỏ qua (thiếu số) thì lần sau đọc gộp hai kỳ.
- **`utility_bills`:** tổng tiền, tổng số điện, ngày đầu, ngày cuối, phần chênh lệch, ảnh. Gắn kỳ chốt số chứa ngày cuối (BR-14).
- **`invoices`**
  - `type` ∈ {move_in, monthly, final, adjustment}.
  - UNIQUE (tenancy_id, period_id, type) cho `move_in`, `monthly`, `final` (partial index). `adjustment` tham chiếu hóa đơn gốc (BR-03).
  - `status` ∈ {draft, sent, partially_paid, paid, cancelled}. **Quá hạn là trường tính**, không lưu trong `status`.
  - `transfer_code` UNIQUE; `public_token` UNIQUE, ngẫu nhiên dài.
  - `due_date` = ngày gửi + `due_days`.
- **`invoice_lines`**
  - Ảnh chụp tên khoản, số lượng, đơn giá, số ngày tính, thành tiền, kỳ chốt số của dòng điện nước. Một dòng có thể gộp hai kỳ khi phòng bị thiếu số.
  - Không tính lại từ bảng phí.
- **`payments`:** nguồn ∈ {cash, bank_auto, bank_manual}, người ghi.
- **`bank_transactions`:** `provider_txn_id` UNIQUE (chống trùng), trạng thái hàng chờ, gợi ý hóa đơn.
- **Đồ đạc và giá đền** (BR-31..BR-34)
  - `handover_items`, `handover_agreements` (khóa sau khi ký).
  - `damage_prices`: giá mua, năm mua, hao mòn %/năm, giữ tối thiểu %, phí sửa.
  - `damage_price_locks`: ngày khóa, ngày mở = ngày khóa + 365.
  - `damage_price_changes`: chỉ thêm, không sửa, không xóa.
  - `damage_price_proposals`: trạng thái ∈ {pending, accepted, declined, expired}, hạn 7 ngày.
  - Giá đền áp cho một lượt thuê = giá lưu trong `handover_items` lúc ký, không đọc lại `damage_prices`.
- **Sổ thu chi** (BR-28, BR-29)
  - `expense_books.owner_user_id` NOT NULL; **không gắn hộ**.
  - `transactions`: `direction` ∈ {income, expense}, `payer_name` cho khoản thu, `locked_at` (sau 3 ngày), lịch sử sửa.
  - **Bỏ nguồn `room_payment`** (BR-12 đã bỏ).
  - `daily_summaries`: UNIQUE (expense_book_id, date).
- **`audit_logs`:** ai, hành động, bảng, id, giá trị trước/sau (JSONB), thời điểm, lý do. Bắt buộc cho hóa đơn, thanh toán, phân quyền, giá phí, giá đền, tất toán, chỉ số sửa tay.

## Index tối thiểu
- `household_id` trên mọi bảng nghiệp vụ nhà trọ.
- `invoices (household_id, period_id, status)`.
- `transactions (expense_book_id, date)`.
- `bank_transactions (match_status)`.
- `meter_readings (meter_id, reading_date)`.

## Kiểm tra sau khi làm
- `alembic upgrade head` rồi `alembic downgrade -1` chạy được trên DB trống.
- Seed được hai nhà mà không sửa schema:
  - nhà mẫu: 4 lầu, 10 phòng; P4 là phòng người nhà; P10 trống; 8 phòng đang thuê;
  - một nhà khác hẳn: dãy trọ 1 tầng, 12 phòng, không đồng hồ nước.
- Dữ liệu seed của nhà mẫu khớp bảng số liệu kiểm thử ở SRS mục 7 (7 hóa đơn, 22.231.000đ).
