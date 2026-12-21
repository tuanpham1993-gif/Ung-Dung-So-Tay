# Sơ đồ cơ sở dữ liệu

Phụ trách: Tuấn. Vẽ bằng Mermaid (`erDiagram`) theo SRS mục 5, cập nhật mỗi khi thêm migration.

Đã có đến migration `0010` (0010: bản 1.1 — households bỏ due_day, collect_mode, thêm due_days, prepaid_refund_mode, rounding đổi thành none/total/line; billing_periods là tháng lịch; meter_readings thêm kind move_in và skipped_by_invoice_id; invoices thêm cancelled, public_token, meter_deferred; 0009: payments; invoices.paid_amount cùng dấu với total, không vượt total; 0008: users.birth_date, gender; households.house_kind, address_line, province_code/name, ward_code/name, address_key; 0007: room_categories, rooms.category_id; 0006: households.rounding thêm line_thousand; 0003: tenancies, tenancy_vehicles; 0005: tenancies thêm damage_deduction, damage_note, penalty_amount; households thêm move_out_cleaning_fee, no_notice_penalty_percent, justified_exit_fee; 0004: meter_readings, utility_bills, invoices, invoice_lines, billing_periods thêm start_date/end_date). Chưa có (đợt sau): bank_transactions, expense_books, categories, transactions, subscriptions, subscription_payments, notifications.

```mermaid
erDiagram
    meters ||--o{ meter_readings : "chỉ số theo kỳ"
    billing_periods ||--o{ meter_readings : ""
    billing_periods ||--o{ utility_bills : ""
    billing_periods ||--o{ invoices : ""
    invoices ||--o{ invoice_lines : "gồm"
    invoices ||--o{ payments : "thu"
    invoices |o--o{ invoices : "điều chỉnh"
    households ||--o{ memberships : "có"
    users ||--o{ memberships : "thuộc"
    households ||--o{ buildings : "có (tùy chọn)"
    households ||--o{ floors : "có (tùy chọn)"
    buildings ||--o{ floors : "chứa"
    households ||--o{ rooms : "có"
    buildings |o--o{ rooms : "chứa"
    floors |o--o{ rooms : "chứa"
    households ||--o{ vehicle_types : "khai báo"
    households ||--o{ fee_templates : "khai báo"
    buildings |o--o{ fee_templates : "phạm vi dãy"
    floors |o--o{ fee_templates : "phạm vi lầu"
    fee_templates ||--o{ fee_price_history : "lịch sử giá"
    fee_templates ||--o{ room_fees : "bật/tắt theo phòng"
    rooms ||--o{ room_fees : ""
    rooms |o--o{ fee_price_history : "giá riêng phòng"
    floors |o--o{ fee_price_history : "giá theo lầu"
    buildings |o--o{ fee_price_history : "giá theo dãy"
    households ||--o{ meters : "khai báo"
    meters ||--o{ meter_rooms : "gắn"
    rooms ||--o{ meter_rooms : "dùng"
    households ||--o{ billing_periods : "kỳ"
    households ||--o{ audit_logs : "ghi vết"
    users ||--o{ audit_logs : "thực hiện"

    households {
        bigint id PK
        string name
        smallint closing_day "ngày chốt số, NULL = chưa cài"
        smallint pending_closing_day "đề nghị đổi ngày chốt chờ chủ nhà xác nhận (BR-27), NULL = không có"
        date pending_closing_from "ngày đầu kỳ áp dụng đề nghị; có cùng lúc với pending_closing_day"
        smallint due_days "hạn đóng: số ngày sau khi gửi"
        smallint reminder_day
        smallint utility_bill_reminder_day
        string prepaid_refund_mode "refund_by_days | no_refund"
        string rounding "none | total | line (BR-18)"
        smallint refund_notice_days "BR-20"
        smallint refund_min_stay_months "BR-20"
        bigint move_out_cleaning_fee "phí vệ sinh khi trả phòng"
        smallint no_notice_penalty_percent "trừ % cọc khi báo trễ"
        bigint justified_exit_fee "phí khi có lý do chính đáng"
        string utility_variance_mode "owner_bears | split_by_usage (BR-21)"
        bigint electricity_max_unit_price "BR-09"
        timestamptz setup_completed_at
        string house_kind "multi_floor | row_house | whole_house | mini_apartment"
        string address_line "số nhà, tên đường"
        string province_code "mã tỉnh 2025"
        string province_name
        string ward_code "mã phường/xã 2025"
        string ward_name
        string address_key "khóa so trùng địa chỉ, có index"
    }
    users {
        bigint id PK
        string username UK
        string phone UK
        string email UK
        string password_hash
        string status "active | locked"
        bool is_system_admin
        bool must_change_password
        int token_version "thu hồi refresh token"
        date birth_date "chỉ chủ nhà thấy"
        string gender "male | female | other"
    }
    memberships {
        bigint id PK
        bigint user_id FK
        bigint household_id FK
        string role "owner | family"
        bool can_edit
    }
    rooms {
        bigint id PK
        bigint household_id FK
        bigint building_id FK "NULL"
        bigint floor_id FK "NULL"
        string code UK "duy nhất trong hộ"
        string type "rental | family | vacant | inactive"
    }
    fee_templates {
        bigint id PK
        bigint household_id FK
        string name
        string calc_method "meter | utility_bill_split | per_person | per_room | per_vehicle | fixed | one_time"
        string meter_type "electric | water, chỉ cho khoản theo đồng hồ"
        bool is_rent "tối đa một khoản mỗi hộ"
        bool prorate "BR-15"
        string scope_type "household | building | floor"
        bool active
    }
    fee_price_history {
        bigint id PK
        bigint fee_template_id FK
        bigint building_id FK "tối đa một trong ba"
        bigint floor_id FK
        bigint room_id FK
        bigint unit_price
        date effective_from "ngày 1 của kỳ (BR-17)"
    }
    room_fees {
        bigint id PK
        bigint room_id FK
        bigint fee_template_id FK
        bool enabled "ghi đè phạm vi áp dụng"
    }
    vehicle_types {
        bigint id PK
        bigint household_id FK
        string name
        bigint monthly_price "BR-16"
    }
    meters {
        bigint id PK
        bigint household_id FK
        string meter_type "electric | water"
        string kind "private | shared"
        string split_method "equal | by_people | by_ratio, chỉ đồng hồ chung (BR-13)"
        string pricing_mode "fixed | utility_bill (BR-09, BR-14)"
        bigint initial_reading
    }
    meter_rooms {
        bigint id PK
        bigint meter_id FK
        bigint room_id FK
        int ratio_bp "phần vạn, chỉ khi chia theo tỉ lệ"
    }
    billing_periods {
        bigint id PK
        bigint household_id FK
        smallint year
        smallint month
        string status "open | closed"
        date start_date "ngày 1 của tháng (BR-11)"
        date end_date "ngày cuối tháng"
    }
    meter_readings {
        bigint id PK
        bigint household_id FK
        bigint meter_id FK
        bigint period_id FK
        string kind "period_end | move_out | move_in"
        bigint tenancy_id FK "chỉ với move_out, move_in"
        bigint skipped_by_invoice_id FK "gửi trước, chưa thu"
        bigint previous_reading
        bigint reading
        date read_on
        text replacement_reason "BR-01"
        bigint old_meter_end
        bigint new_meter_start
    }
    utility_bills {
        bigint id PK
        bigint household_id FK
        bigint period_id FK
        bigint meter_id FK "NULL = cả nhà"
        bigint total_amount
        bigint total_kwh
    }
    invoices {
        bigint id PK
        bigint household_id FK
        bigint period_id FK
        bigint room_id FK
        bigint tenancy_id FK
        string kind "monthly | move_in | final | adjustment"
        bigint adjusts_invoice_id FK
        string status "draft | sent | partially_paid | paid | cancelled"
        bigint subtotal
        bigint rounding_adjustment
        bigint total
        bigint paid_amount
        date due_date
        string transfer_code UK
        string public_token UK "xem không cần đăng nhập"
        boolean meter_deferred "gửi trước tiền phòng"
    }
    invoice_lines {
        bigint id PK
        bigint invoice_id FK
        bigint fee_template_id FK
        string label
        bigint quantity
        bigint unit_price
        int days
        int period_days
        bigint amount
        jsonb meta
    }
    audit_logs {
        bigint id PK
        bigint household_id FK "NULL"
        bigint user_id FK "NULL"
        string action
        string table_name
        bigint record_id
        jsonb before_value
        jsonb after_value
    }
    payments {
        bigint id PK
        bigint household_id FK
        bigint invoice_id FK
        bigint amount "khác 0, cùng dấu tổng hóa đơn"
        string method "cash | transfer | bank"
        date paid_on
        bigint received_by FK
        string idempotency_key "duy nhất theo hộ"
        timestamptz voided_at "hủy, không xóa"
        string void_reason
    }
```

## Quyết định thiết kế đáng chú ý
- **Giá phòng không nằm ở `rooms`.** Tiền phòng là khoản phí `is_rent` trong `fee_templates`; giá chung của hộ, giá theo dãy/lầu và giá riêng từng phòng đều là bản ghi trong `fee_price_history`. Nhờ vậy BR-02 (giá 3 cấp) và BR-17 (đổi giá từ kỳ chọn) áp dụng giống nhau cho mọi khoản. SRS ghi "giá phòng" trong `rooms` và "đơn giá riêng" trong `room_fees`; hai chỗ đó dùng `fee_price_history` thay thế để chỉ có một nguồn giá.
- **Phân giải giá** (`app/services/pricing.py`): bản ghi mới nhất có `effective_from` ≤ kỳ, ưu tiên phòng > lầu > dãy > chung của hộ.
- **Điện không tính trùng:** khoản `meter` chỉ dùng khi đồng hồ của phòng có `pricing_mode = fixed`, khoản `utility_bill_split` chỉ dùng khi `pricing_mode = utility_bill` (`meter_fee_state`).
- **Bổ sung ngoài SRS:** `users.token_version` (thu hồi refresh token), `households.setup_completed_at` và `electricity_max_unit_price`, `meters.initial_reading` (chỉ số cũ của kỳ đầu tiên).
