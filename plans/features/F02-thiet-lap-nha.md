# F02 – Thiết lập nhà

| | |
|---|---|
| Người làm | Tuấn |
| Nhánh | `feature/f02-thiet-lap-nha` (tách từ `develop`, PR vào `develop`) |
| Đợt | 2 (xem `docs/PHAN-CONG.md` mục 3) |
| Trạng thái | Chưa bắt đầu |
| Yêu cầu | FR-SET-01..09 (FR-SET-10 để sau) |
| Quy tắc nghiệp vụ | BR-02, BR-11, BR-13, BR-16, BR-17, BR-18, BR-19, BR-20, BR-21 |
| Skill gợi ý | sotay-database-schema, sotay-room-billing |

## Mục tiêu
Chủ nhà tự khai báo nhà theo khung chung (dãy, lầu, phòng, bảng phí, đồng hồ, loại xe, chu kỳ) mà không sửa code.

## Công việc
Người làm tính năng tự tick trong PR của mình.

### Database
- [x] Migration: buildings, floors, rooms
- [x] Migration: fee_templates, room_fees, fee_price_history
- [x] Migration: meters, meter_rooms, vehicle_types, billing_periods
- [x] Index và ràng buộc theo household_id; kiểm tra bằng skill sotay-database-schema

### Backend
- [x] FR-SET-01 trình thiết lập 5 bước (tự sinh phòng theo số dãy/lầu/phòng)
- [x] FR-SET-02 thêm, bớt, đổi tên, sắp xếp phòng không ảnh hưởng hóa đơn đã lập (BR-19)
- [x] FR-SET-03 khoản phí và cách tính, cờ tính theo ngày
- [x] FR-SET-04 giá 3 cấp (hộ, dãy/lầu, phòng), áp dụng hàng loạt, sao chép (BR-02)
- [x] FR-SET-05 đồng hồ riêng/chung/không có (BR-13)
- [x] FR-SET-06 loại xe và giá giữ xe (BR-16)
- [x] FR-SET-07 chu kỳ thu, kiểu thu, làm tròn, điều kiện hoàn cọc
- [x] FR-SET-08 đổi giá có hiệu lực từ kỳ chọn, lưu lịch sử (BR-17)
- [x] FR-SET-09 loại phòng: cho thuê, người nhà, trống, ngưng

### Frontend
- [x] 5 màn hình thiết lập theo trình 5 bước
- [x] Màn sửa cấu trúc nhà và bảng phí sau khi thiết lập

### Test
- [x] Test sinh phòng và cấu trúc linh hoạt
- [x] Test giá 3 cấp và lịch sử giá (đổi từ kỳ sau, hóa đơn trước không đổi)

### Loại phòng (thêm 16/12/2026, theo yêu cầu anh Tuấn)
- [x] Bảng `room_categories` (tên, số người tối đa, giá gợi ý), `rooms.category_id` (migration 0007); API `/households/current/room-categories` có test quyền
- [x] Nhận người thuê hoặc sửa số người: vượt số người tối đa của loại phòng thì báo 422 tại chỗ
- [x] Màn Cấu trúc: thêm, sửa, xóa loại phòng; chọn loại cho từng phòng; bước Bảng phí điền sẵn giá gợi ý vào giá riêng của phòng

### Nạp nhà từ file (thêm 16/12/2026)
- [x] `python -m scripts.nap_nha nha.json --phone ...`: tạo chủ nhà, cài đặt thu tiền và hoàn cọc, lầu (kể cả lầu trống), loại phòng, phòng đặt tên theo người ở, giá riêng, bảng phí, đồng hồ điện nước từng phòng. Kiểm tra file trước khi ghi; ô null để chủ nhà nhập; in danh sách việc còn lại (ngày vào, cọc). File dữ liệu của nhà không commit.

### Đăng ký nhà 3 bước (thêm 16/12/2026, anh Tuấn duyệt tạm; kế hoạch ở thư mục dự án `thiet-ke-dang-ky-nha/ke-hoach.md`)
- [x] Migration 0008: `users.birth_date`, `users.gender`; `households.house_kind`, địa chỉ (số nhà, mã và tên tỉnh, phường/xã), `address_key`
- [x] Danh mục 34 tỉnh, 3.321 phường/xã từ 1/7/2025 (`app/data/dia_gioi_2025.json`, tạo bằng `python -m scripts.tao_dia_gioi`); API `/admin-units/provinces`, `/admin-units/provinces/{code}/wards`
- [x] `GET/PATCH /auth/me/profile`: họ tên, ngày sinh, giới tính, SĐT (SĐT trùng tài khoản khác → 409); nhật ký che ngày sinh, giới tính
- [x] `PUT /households/current/registration`: cùng chủ trùng địa chỉ (đã chuẩn hóa) → 409; khác phường → cho; chủ khác cùng địa chỉ → cho, ghi cờ nhật ký; trùng tên nhà cùng chủ → nhắc; đổi kiểu nhà khi đã có phòng → 409
- [x] Màn B1 Chủ nhà, B2 Kiểu nhà (chỉ mở Nhà nhiều lầu, Dãy nhà trọ; Nguyên căn, Chung cư mini → 404), B3 Dựng nhà (tầng trệt: mặt bằng / phòng thuê / chủ ở; dãy A1 hoặc 101); sau đó là Bảng phí, Đồng hồ, Chu kỳ cũ
- [x] Test: 8 unit, 33 tích hợp; `build-plan.test.ts`, `fold.test.ts`

## Điểm nối với tính năng khác
Cung cấp cho tính năng khác: model và repository households, rooms, fee_templates, meters, billing_periods.

## Tiêu chí nghiệm thu (SRS mục 7)
- [ ] Tạo hộ 4 lầu, 10 phòng (8 cho thuê, P8 và P10 là người nhà) trong tối đa 15 phút
- [x] Thiết lập được một nhà khác hẳn nhà mẫu (dãy trọ 1 tầng, 12 phòng, không đồng hồ nước, nước 100.000đ/người) mà không sửa code
- [x] Đổi giá từ kỳ sau thì hóa đơn kỳ trước không đổi

## Ghi chú
Không ghi cứng số phòng, đơn giá, ngày chốt, mốc hoàn cọc của bất kỳ nhà nào.
