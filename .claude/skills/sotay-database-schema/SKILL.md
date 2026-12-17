---
name: "sotay-database-schema"
description: "Thiết kế, kiểm tra và triển khai database cho dự án Sổ tay tài chính gia đình (PostgreSQL, SQLAlchemy, Alembic). Dùng khi tạo hoặc sửa bảng, model, migration, index, ràng buộc của dự án này."
---

# Database — Sổ tay tài chính gia đình

Tài liệu: `docs/SRS.md`, `docs/BA.md`. Luật chung của dự án: `AGENTS.md` (ưu tiên hơn skill này nếu khác nhau).

## Trước khi thay đổi
1. Đọc SRS mục 5 (Yêu cầu dữ liệu) và BA mục 5 (khung thiết lập chung, quy tắc BR-01..BR-23).
2. Đọc model và migration hiện có. Không tạo bảng, trường hoặc quan hệ nào không có căn cứ từ SRS, BA hoặc code hiện tại.
3. Mỗi thay đổi phải giải thích: lý do, căn cứ (mã FR/BR), phụ thuộc, tác động tới API.

## Nguyên tắc gốc
- App chỉ cung cấp **khung chung**; mỗi hộ tự khai báo cấu trúc nhà, đồng hồ, bảng phí, loại xe, chu kỳ. Không seed cứng giá trị của nhà nào vào migration; nhà mẫu chỉ nằm trong dữ liệu seed dành cho demo/kiểm thử.
- **Multi-tenant:** mọi bảng nghiệp vụ có `household_id` (FK, NOT NULL, có index). Ngoại lệ: `users`, bảng hệ thống của quản trị.
- **Tiền:** luôn `BIGINT` theo đơn vị đồng. Cấm FLOAT/REAL/NUMERIC có phần thập phân cho tiền. Tỉ lệ chia đồng hồ lưu dạng số nguyên (ví dụ phần vạn) hoặc tử/mẫu.
- **Chỉ số:** số nguyên không âm. **Thời gian:** `TIMESTAMPTZ`; ngày vào/ra dùng `DATE`. Mọi bảng có `created_at`, `updated_at`.
- **Không xóa cứng** hóa đơn, thanh toán, lượt thuê, giao dịch. Không bao giờ xóa dữ liệu khi hộ hết gói.
- **Migration:** chỉ qua Alembic, có `downgrade()`; không sửa migration đã áp dụng.

## Thực thể (SRS mục 5)
households, users, memberships, buildings, floors, rooms, tenancies, vehicle_types, tenancy_vehicles, fee_templates, room_fees, fee_price_history, billing_periods, meters, meter_rooms, utility_bills, meter_readings, invoices, invoice_lines, payments, bank_transactions, expense_books, categories, transactions, subscriptions, subscription_payments, notifications, audit_logs.

## Ràng buộc theo nghiệp vụ
- `households`: ngày chốt số, hạn đóng, ngày nhắc, ngày nhắc nhập hóa đơn điện lực, kiểu thu (trả trước/trả sau), làm tròn (không/1.000đ), số ngày báo trước và thời gian ở tối thiểu để hoàn cọc, cách xử lý chênh lệch điện, tài khoản nhận tiền.
- Cấu trúc: households → buildings (tùy chọn) → floors (tùy chọn) → rooms. `rooms.building_id`, `rooms.floor_id` cho phép NULL. `rooms.type` ∈ {rental, family, vacant, inactive}.
- `memberships`: UNIQUE (user_id, household_id); `role` ∈ {owner, family}; cờ `can_edit`. Quyền quản trị hệ thống lưu riêng trên `users` (ví dụ `is_system_admin`), không phải một role trong hộ.
- `tenancies`: mỗi lượt thuê một bản ghi; tối đa một lượt đang hiệu lực mỗi phòng (partial unique index trên `room_id` WHERE `end_date IS NULL`). Trường: số người, ngày vào, ngày báo trả phòng, ngày ra, tiền cọc, kết quả hoàn cọc (hoàn/không hoàn, số tiền, có du di không, ghi chú du di), ảnh hợp đồng. Du di thì ghi chú NOT NULL (CHECK).
- `vehicle_types` (hộ, tên loại, giá/tháng); `tenancy_vehicles` (lượt thuê, loại xe, biển số tùy chọn, ngày bắt đầu/kết thúc). Không lưu "số xe" dạng một con số trên tenancies.
- `fee_templates.calc_method` ∈ {meter, utility_bill_split, per_person, per_room, per_vehicle, fixed, one_time}; có phạm vi áp dụng (hộ/dãy/lầu) và cờ `prorate`.
- `room_fees` ghi đè giá (BR-02): UNIQUE (room_id, fee_template_id).
- `fee_price_history`: đơn giá + `effective_from_period`; giá áp dụng cho kỳ = bản ghi mới nhất có hiệu lực (BR-17).
- `billing_periods`: UNIQUE (household_id, year, month).
- `meters`: loại (điện/nước), kiểu (riêng/chung), cách chia (đều/theo người/tỉ lệ), cách tính giá (cố định/hóa đơn điện lực). `meter_rooms`: UNIQUE (meter_id, room_id), tỉ lệ.
- `utility_bills`: UNIQUE (household_id, period_id, meter_id hoặc cấp hộ); tổng tiền, tổng số điện, phần chênh lệch, ảnh hóa đơn.
- `meter_readings`: UNIQUE (meter_id, period_id); chỉ số cũ/mới; khi mới < cũ bắt buộc `replacement_reason` và `new_meter_start` (BR-01).
- `invoices`: UNIQUE (room_id, period_id) cho hóa đơn gốc; bản điều chỉnh tham chiếu hóa đơn gốc (BR-03). `status` ∈ {draft, sent, partially_paid, paid, overdue}. `transfer_code` UNIQUE. Có loại hóa đơn tháng / cuối kỳ (trả phòng).
- `invoice_lines`: ảnh chụp tên khoản, số lượng, đơn giá, số ngày tính, thành tiền; không tính lại từ bảng phí.
- `bank_transactions.provider_txn_id` UNIQUE (chống trùng webhook).
- `expense_books`: chủ sở hữu là hộ HOẶC người dùng, đúng một trong hai (CHECK).
- `transactions.source` ∈ {manual, room_payment}; khoản từ tiền phòng có `payment_id` UNIQUE (BR-12).
- `audit_logs`: ai, hành động, bảng, id, giá trị trước/sau (JSONB), thời điểm. Bắt buộc cho hóa đơn, thanh toán, phân quyền, hoàn cọc và du di.

## Index tối thiểu
`household_id` trên mọi bảng nghiệp vụ; `invoices (household_id, period_id, status)`; `transactions (expense_book_id, date)`; `bank_transactions (match_status)`; `meter_readings (period_id)`.

## Kiểm tra sau khi làm
- `alembic upgrade head` rồi `alembic downgrade -1` chạy được trên DB trống.
- Seed được nhà mẫu (4 lầu, 10 phòng; P8, P10 là phòng người nhà, dùng chung đồng hồ với nhà) VÀ một nhà khác hẳn (dãy trọ 1 tầng, 12 phòng, không đồng hồ nước) mà không sửa schema.