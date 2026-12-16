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
- [ ] Migration: buildings, floors, rooms
- [ ] Migration: fee_templates, room_fees, fee_price_history
- [ ] Migration: meters, meter_rooms, vehicle_types, billing_periods
- [ ] Index và ràng buộc theo household_id; kiểm tra bằng skill sotay-database-schema

### Backend
- [ ] FR-SET-01 trình thiết lập 5 bước (tự sinh phòng theo số dãy/lầu/phòng)
- [ ] FR-SET-02 thêm, bớt, đổi tên, sắp xếp phòng không ảnh hưởng hóa đơn đã lập (BR-19)
- [ ] FR-SET-03 khoản phí và cách tính, cờ tính theo ngày
- [ ] FR-SET-04 giá 3 cấp (hộ, dãy/lầu, phòng), áp dụng hàng loạt, sao chép (BR-02)
- [ ] FR-SET-05 đồng hồ riêng/chung/không có (BR-13)
- [ ] FR-SET-06 loại xe và giá giữ xe (BR-16)
- [ ] FR-SET-07 chu kỳ thu, kiểu thu, làm tròn, điều kiện hoàn cọc
- [ ] FR-SET-08 đổi giá có hiệu lực từ kỳ chọn, lưu lịch sử (BR-17)
- [ ] FR-SET-09 loại phòng: cho thuê, người nhà, trống, ngưng

### Frontend
- [ ] 5 màn hình thiết lập theo trình 5 bước
- [ ] Màn sửa cấu trúc nhà và bảng phí sau khi thiết lập

### Test
- [ ] Test sinh phòng và cấu trúc linh hoạt
- [ ] Test giá 3 cấp và lịch sử giá (đổi từ kỳ sau, hóa đơn trước không đổi)

## Điểm nối với tính năng khác
Cung cấp cho tính năng khác: model và repository households, rooms, fee_templates, meters, billing_periods.

## Tiêu chí nghiệm thu (SRS mục 7)
- [ ] Tạo hộ 4 lầu, 10 phòng (8 cho thuê, P8 và P10 là người nhà) trong tối đa 15 phút
- [ ] Thiết lập được một nhà khác hẳn nhà mẫu (dãy trọ 1 tầng, 12 phòng, không đồng hồ nước, nước 100.000đ/người) mà không sửa code
- [ ] Đổi giá từ kỳ sau thì hóa đơn kỳ trước không đổi

## Ghi chú
Không ghi cứng số phòng, đơn giá, ngày chốt, mốc hoàn cọc của bất kỳ nhà nào.
