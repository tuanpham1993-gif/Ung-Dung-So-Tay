# F03 – Người thuê, trả phòng, hoàn cọc, du di

| | |
|---|---|
| Người làm | Tuấn |
| Nhánh | `feature/f03-nguoi-thue-tra-phong` (tách từ `develop`, PR vào `develop`) |
| Đợt | 3-4 (xem `docs/PHAN-CONG.md` mục 3) |
| Trạng thái | Đang làm |
| Yêu cầu | FR-ROOM-02, FR-ROOM-09 (FR-ROOM-10 nên có) |
| Quy tắc nghiệp vụ | BR-07, BR-15, BR-20 |
| Skill gợi ý | sotay-room-billing, sotay-database-schema |

## Mục tiêu
Quản lý lượt thuê từ vào ở đến trả phòng, tính hoàn cọc theo quy tắc hộ tự cài, cho phép du di có ghi vết.

## Công việc
Người làm tính năng tự tick trong PR của mình.

### Database
- [x] Migration: tenancies, tenancy_vehicles

### Backend
- [x] FR-ROOM-02 người thuê: tên, số điện thoại, số người, xe theo loại, ngày vào, tiền cọc
- [x] `tenancy_service.get_active_tenancy(room_id)`, `get_tenancy_for_period(room_id, period)` (điểm nối cho tính năng khác)
- [x] FR-ROOM-09 ghi ngày báo trả phòng, chốt ngày trả phòng (`move-out-notice`, `move-out`)
- [ ] FR-ROOM-09 tạo hóa đơn cuối kỳ khi trả phòng (gọi `billing_service.create_final_invoice`, chờ F07)
- [ ] Tất toán: số hoàn = cọc − nợ hóa đơn cuối kỳ − hư hỏng có ghi chú (BR-06, chờ F07)
- [x] Kiểm tra điều kiện hoàn cọc theo cài đặt của hộ (BR-20), đề xuất hoàn hoặc không hoàn
- [x] Du di: bắt buộc ghi chú, ghi audit log
- [x] Khóa tài khoản người thuê khi trả phòng (FR-AUTH-05, phối hợp F01)
- [ ] FR-ROOM-10 hợp đồng: ngày bắt đầu, ảnh, nhắc xem giá sau 12 tháng (nên có)

### Frontend
- [x] Màn vào ở, sửa thông tin người thuê và xe
- [x] Màn báo trả phòng, xem đề xuất hoàn cọc, du di (trong màn Phòng)

### Test
- [x] Test hoàn cọc: ở 8 tháng báo trước 30 ngày, nợ 422.000đ, cọc 2.800.000đ thì hoàn 2.378.000đ
- [x] Test không hoàn: báo trước 10 ngày; ở 4 tháng; du di có ghi chú và audit log
- [x] Test số ngày ở: vào ngày 10, trả ngày 25 cùng tháng là 15 ngày

## Điểm nối với tính năng khác
Dùng từ tính năng khác: `billing_service.create_final_invoice(tenancy_id)`, `get_outstanding_by_tenancy(tenancy_id)`.

## Tiêu chí nghiệm thu (SRS mục 7)
- [ ] Ở 8 tháng, báo trước 30 ngày, cọc 2.800.000đ, hóa đơn cuối kỳ còn nợ 422.000đ: app đề xuất hoàn 2.378.000đ
- [ ] Ở 8 tháng nhưng báo trước 10 ngày: app đề xuất không hoàn cọc, hóa đơn cuối kỳ thu riêng
- [ ] Ở 8 tháng, báo trước 15 ngày: app đề xuất không hoàn; chủ nhà chọn du di thì phải nhập ghi chú, cọc được hoàn và audit log ghi lại
- [ ] Ở 4 tháng dù báo trước đủ 30 ngày: không hoàn cọc
- [ ] Người thuê vào ở ngày 10, trả phòng ngày 25 cùng tháng: số ngày ở là 15

## Cách làm (đã duyệt 16/12/2026)
Chia hai phần vì hóa đơn cuối kỳ thuộc F07:
1. Phần 1 (đã làm): báo trả phòng, đề xuất hoàn cọc theo cài đặt hộ, chốt trả phòng, du di có ghi chú và audit log, khóa tài khoản người thuê.
2. Phần 2 (sau F07): tạo hóa đơn cuối kỳ khi chốt trả phòng và tính số tiền hoàn (`refund_amount`).

Quy ước: số tháng ở đếm theo tháng lịch tròn (vào 10/1 thì đủ 6 tháng từ 10/7; vào ngày 31 thì mốc là ngày cuối tháng đích). Số ngày báo trước = ngày trả phòng − ngày báo. Chỉ chốt trả phòng khi ngày trả không sau hôm nay (giờ Việt Nam).

## Ghi chú
Mỗi thay đổi công thức tiền phải có test trong backend/tests/unit/.
