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
- [x] FR-ROOM-09 tạo và gửi hóa đơn cuối kỳ khi chốt trả phòng, chỉ số ghi ngày trả (`billing_service.build_final_invoice`)
- [x] Tất toán: số hoàn = cọc − hóa đơn cuối kỳ − hư hỏng có ghi chú (BR-06, `billing_calculator.settle_deposit`)
- [x] Kiểm tra điều kiện hoàn cọc theo cài đặt của hộ (BR-20), đề xuất hoàn hoặc không hoàn
- [x] Du di: bắt buộc ghi chú, ghi audit log
- [x] Khóa tài khoản người thuê khi trả phòng (FR-AUTH-05, phối hợp F01)
- [ ] FR-ROOM-10 hợp đồng: ngày bắt đầu, ảnh, nhắc xem giá sau 12 tháng (nên có)

### Frontend
- [x] Màn vào ở, sửa thông tin người thuê và xe
- [x] Màn báo trả phòng, xem đề xuất hoàn cọc, du di (trong màn Phòng)
- [x] Chốt trả phòng: nhập chỉ số ngày trả, khấu trừ hư hỏng, xem kết quả tất toán

### Test
- [x] Test hoàn cọc: ở 8 tháng báo trước 30 ngày, nợ 422.000đ, cọc 2.800.000đ thì hoàn 2.378.000đ
- [x] Test không hoàn: báo trước 10 ngày; ở 4 tháng; du di có ghi chú và audit log
- [x] Test số ngày ở: vào ngày 10, trả ngày 25 cùng tháng là 15 ngày

## Điểm nối với tính năng khác
Dùng từ tính năng khác: `billing_service.create_final_invoice(tenancy_id)`, `get_outstanding_by_tenancy(tenancy_id)`.

## Tiêu chí nghiệm thu (SRS mục 7)
- [x] Ở 8 tháng, báo trước 30 ngày, cọc 2.800.000đ, hóa đơn cuối kỳ còn nợ 422.000đ: app đề xuất hoàn 2.378.000đ
- [x] Ở 8 tháng nhưng báo trước 10 ngày: app đề xuất không hoàn cọc, hóa đơn cuối kỳ thu riêng
- [x] Ở 8 tháng, báo trước 15 ngày: app đề xuất không hoàn; chủ nhà chọn du di thì phải nhập ghi chú, cọc được hoàn và audit log ghi lại
- [x] Ở 4 tháng dù báo trước đủ 30 ngày: không hoàn cọc
- [x] Người thuê vào ở ngày 10, trả phòng ngày 25 cùng tháng: số ngày ở là 15

## Cách làm (đã duyệt 16/12/2026)
Chia hai phần vì hóa đơn cuối kỳ thuộc F07:
1. Phần 1 (đã làm): báo trả phòng, đề xuất hoàn cọc theo cài đặt hộ, chốt trả phòng, du di có ghi chú và audit log, khóa tài khoản người thuê.
2. Phần 2 (đã làm, sau F07): chốt trả phòng = tất toán trong một transaction: ghi chỉ số ngày trả phòng (đồng hồ riêng), lập và gửi hóa đơn cuối kỳ, khấu trừ hư hỏng (bắt buộc ghi lý do, migration 0005), tính tiền trả lại hoặc còn nợ. Thiếu chỉ số thì 409, không đổi gì.

Cách nhà anh Tuấn tính (chốt 16/12/2026, đều là cài đặt của hộ):
- Ở đủ tháng, báo trước đủ ngày: hoàn cọc; cọc trừ hóa đơn cuối kỳ, dư trả lại.
- Ở đủ tháng, báo trước chưa đủ: trừ `no_notice_penalty_percent`% cọc (nhà anh 50%), phần còn lại tính như trên. Để trống thì mất cọc.
- Có lý do chính đáng (chủ nhà đánh dấu, bắt buộc ghi lý do): chỉ trừ `justified_exit_fee` (nhà anh 200.000đ phí môi giới).
- Ở chưa đủ tháng: mất cọc, hóa đơn cuối kỳ thu riêng, không trả lại tiền đã thu trước cho ngày chưa ở.
- Tính tiền phòng hết ngày dọn đi; dọn đi đúng ngày chốt thì coi như ở hết kỳ trước.

Công thức tất toán (BR-06): hoàn cọc thì trả lại = cọc − hóa đơn cuối kỳ − hư hỏng (âm thì người thuê còn nợ). Không hoàn cọc thì nhà giữ cọc, không khấu trừ hư hỏng vào cọc, chỉ tính hóa đơn cuối kỳ; nhà thu trước dư (hóa đơn âm) thì vẫn trả lại phần đó. Phí vệ sinh khi trả phòng là cài đặt của hộ (`households.move_out_cleaning_fee`), cộng thành một dòng của hóa đơn cuối kỳ; chủ nhà đánh dấu "trả phòng sạch như ban đầu" thì miễn. Hạn chế: nợ chỉ gồm hóa đơn cuối kỳ; hóa đơn tháng chưa trả sẽ trừ thêm khi F08 ghi nhận thanh toán.

Quy ước: số tháng ở đếm theo tháng lịch tròn (vào 10/1 thì đủ 6 tháng từ 10/7; vào ngày 31 thì mốc là ngày cuối tháng đích). Số ngày báo trước = ngày trả phòng − ngày báo. Chỉ chốt trả phòng khi ngày trả không sau hôm nay (giờ Việt Nam).

## Ghi chú
Mỗi thay đổi công thức tiền phải có test trong backend/tests/unit/.
