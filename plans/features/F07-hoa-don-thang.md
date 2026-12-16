# F07 – Hóa đơn tháng

| | |
|---|---|
| Người làm | Tuấn |
| Nhánh | `feature/f07-hoa-don-thang` (tách từ `develop`, PR vào `develop`) |
| Đợt | 3 (xem `docs/PHAN-CONG.md` mục 3) |
| Trạng thái | Chưa bắt đầu |
| Yêu cầu | FR-ROOM-01, 03, 04, 11 |
| Quy tắc nghiệp vụ | BR-01, BR-03, BR-04, BR-08, BR-14, BR-15, BR-21 |
| Skill gợi ý | sotay-room-billing, sotay-database-schema |

## Mục tiêu
Nhập chỉ số, tạo hóa đơn cho mọi phòng cho thuê của kỳ, xem trước rồi gửi; tính đúng theo ngày, đồng hồ chung, hóa đơn điện lực, giá xe theo loại.

## Công việc
Người làm tính năng tự tick trong PR của mình.

### Database
- [ ] Migration: meter_readings, utility_bills, invoices, invoice_lines

### Backend
- [ ] FR-ROOM-01 danh sách phòng theo lầu, trạng thái thu tiền của kỳ
- [ ] FR-ROOM-03 nhập chỉ số theo đồng hồ, kiểm tra BR-01
- [ ] FR-ROOM-11 hóa đơn điện lực: đơn giá bình quân (BR-14), chênh lệch (BR-21)
- [ ] FR-ROOM-04 công thức tính tiền, tính theo ngày (BR-15), xem trước, gửi
- [ ] `billing_service.create_final_invoice(tenancy_id)`, `get_outstanding_by_tenancy(tenancy_id)` (điểm nối cho tính năng khác)
- [ ] Hóa đơn lưu ảnh chụp giá tại thời điểm lập

### Frontend
- [ ] Màn nhập chỉ số /chu-nha/chi-so
- [ ] Màn tạo, xem trước, gửi hóa đơn /chu-nha/hoa-don

### Test
- [ ] Unit test công thức: P3 ra 3.692.000đ
- [ ] Unit test tính theo ngày: vào ngày 16 tháng 31 ngày, phòng 2.000.000đ ra 1.032.258đ
- [ ] Unit test đơn giá bình quân: 1.000.000đ cho 400 số ra 2.500đ, 92 số ra 230.000đ
- [ ] Unit test chênh lệch điện 100.000đ; giá xe theo loại; đồng hồ chung

## Điểm nối với tính năng khác
Dùng từ tính năng khác: `tenancy_service.get_active_tenancy`, `get_tenancy_for_period`; model F02.

## Tiêu chí nghiệm thu (SRS mục 7)
- [ ] Hóa đơn mẫu của P3 ra đúng 3.692.000đ
- [ ] Người thuê vào ở ngày 16 của tháng có 31 ngày, tiền phòng 2.000.000đ: ra 1.032.258đ (không làm tròn)
- [ ] Hóa đơn điện lực 1.000.000đ cho 400 số: đơn giá bình quân 2.500đ; phòng dùng 92 số ra 230.000đ
- [ ] Phòng có 1 xe tay ga và 1 xe số tính đúng theo giá từng loại do hộ đặt
- [ ] Hóa đơn điện lực 1.000.000đ, tổng điện thu từ các phòng 900.000đ: hiển thị chênh lệch 100.000đ
- [ ] Tạo hóa đơn cho 10 phòng dưới 3 giây (NFR-01)

## Ghi chú
Tiền là int/BIGINT, cấm float. Mỗi thay đổi công thức phải có test.
