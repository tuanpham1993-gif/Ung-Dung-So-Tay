# F07 – Hóa đơn tháng

| | |
|---|---|
| Người làm | Tuấn |
| Nhánh | `feature/f07-hoa-don-thang` (tách từ `develop`, PR vào `develop`) |
| Đợt | 3 (xem `docs/PHAN-CONG.md` mục 3) |
| Trạng thái | Đang làm |
| Yêu cầu | FR-ROOM-01, 03, 04, 11 |
| Quy tắc nghiệp vụ | BR-01, BR-03, BR-04, BR-08, BR-14, BR-15, BR-21 |
| Skill gợi ý | sotay-room-billing, sotay-database-schema |

## Mục tiêu
Nhập chỉ số, tạo hóa đơn cho mọi phòng cho thuê của kỳ, xem trước rồi gửi; tính đúng theo ngày, đồng hồ chung, hóa đơn điện lực, giá xe theo loại.

## Công việc
Người làm tính năng tự tick trong PR của mình.

### Database
- [x] Migration: meter_readings, utility_bills, invoices, invoice_lines (0004)

### Backend
- [x] FR-ROOM-01 danh sách phòng theo lầu, trạng thái thu tiền của kỳ, tổng phải thu/đã thu/còn nợ (`GET /billing/periods/{y}/{m}/collection`, làm cùng F08)
- [x] FR-ROOM-03 nhập chỉ số theo đồng hồ, kiểm tra BR-01
- [x] FR-ROOM-11 hóa đơn điện lực: đơn giá bình quân (BR-14)
- [x] Chênh lệch điện (BR-21)
- [x] FR-ROOM-04 công thức tính tiền, tính theo ngày (BR-15), xem trước, gửi; bản điều chỉnh (BR-03); hóa đơn vào ở (thu trước)
- [x] `billing_service.get_outstanding_by_tenancy(tenancy_id)` (điểm nối cho tính năng khác)
- [x] `billing_service.create_final_invoice` + API `final-invoice`: chỉ số ghi ngày trả phòng, phí cố định đến ngày trả trừ phần đã thu trước
- [x] Hóa đơn lưu ảnh chụp giá tại thời điểm lập

### Frontend
- [x] Màn nhập chỉ số /chu-nha/chi-so
- [x] Màn tạo, xem trước, gửi hóa đơn /chu-nha/hoa-don

### Test
- [x] Unit test công thức: P3 ra 3.692.000đ
- [x] Unit test tính theo ngày: vào ngày 16 tháng 31 ngày, phòng 2.000.000đ ra 1.032.258đ
- [x] Unit test đơn giá bình quân: 1.000.000đ cho 400 số ra 2.500đ, 92 số ra 230.000đ
- [x] Unit test chênh lệch điện 100.000đ; giá xe theo loại; đồng hồ chung

## Điểm nối với tính năng khác
Dùng từ tính năng khác: `tenancy_service.get_active_tenancy`, `get_tenancy_for_period`; model F02.

## Tiêu chí nghiệm thu (SRS mục 7)
- [x] Hóa đơn mẫu của P3 ra đúng 3.692.000đ
- [x] Người thuê vào ở ngày 16 của tháng có 31 ngày, tiền phòng 2.000.000đ: ra 1.032.258đ (không làm tròn)
- [x] Hóa đơn điện lực 1.000.000đ cho 400 số: đơn giá bình quân 2.500đ; phòng dùng 92 số ra 230.000đ
- [x] Phòng có 1 xe tay ga và 1 xe số tính đúng theo giá từng loại do hộ đặt
- [x] Hóa đơn điện lực 1.000.000đ, tổng điện thu từ các phòng 900.000đ: hiển thị chênh lệch 100.000đ
- [ ] Tạo hóa đơn cho 10 phòng dưới 3 giây (NFR-01)

## Cách làm (đã duyệt 16/12/2026)
Chia 3 PR: (1) dữ liệu, chỉ số, hóa đơn điện lực; (2) tính và lập hóa đơn, `create_final_invoice`, F03 phần 2; (3) giao diện.

Quy ước đã chốt với chủ dự án:
- Kỳ (year, month) chạy từ ngày chốt của tháng đó đến trước ngày chốt tháng sau, theo `households.closing_day`
  (nhà anh Tuấn chốt ngày 3: kỳ 12/2026 = 03/12 → 02/01). "Số ngày của kỳ" khi tính theo ngày (BR-15) là số ngày của khoảng này.
  Khác ví dụ BA mục 5.6 (dùng tháng lịch); với hộ chốt ngày 1 thì hai cách trùng nhau.
- Kiểu thu trước (`collect_mode = prepaid`): vào ở thu tiền phòng đến hết kỳ (tính theo ngày) bằng hóa đơn `move_in`;
  hóa đơn kỳ = tiền phòng kỳ sắp tới + điện nước kỳ vừa dùng. Kiểu thu cuối kỳ: tiền phòng và điện nước cùng kỳ.
- Kiểu thu trước: wifi, rác, giữ xe cũng thu trước cùng tiền phòng; chỉ điện nước thu sau (giả định, chờ xác nhận).
- BR-21 mới hiển thị chênh lệch; chế độ "chia thêm cho các phòng theo số điện" chưa làm.
- Trả phòng giữa kỳ: ngày trả phòng chốt luôn chỉ số điện nước (meter_readings.kind = move_out); người ở sau trong cùng kỳ chỉ trả từ số này. Đồng hồ chung chưa tính phần của người trả phòng.
- Thay đồng hồ (BR-01): số dùng = (chỉ số cuối đồng hồ cũ − chỉ số cũ) + (chỉ số mới − chỉ số đầu đồng hồ mới).

### Chỉnh theo sổ thu tiền thật của nhà anh Tuấn (chốt 16/12/2026)
- Kiểu thu trước: **chỉ tiền phòng** thu trước (kỳ sau); wifi, rác, xe và các phí cố định khác thu sau cùng điện nước của kỳ vừa ở (đúng BA mục 5.6 "tiền phòng thu trước và điện nước thu sau").
- Hóa đơn vào ở: thu ngay **một tháng tiền phòng tính từ ngày vào** (vào 9/3 thì trả 9/3 → 9/4). Lần thu đầu sau đó chỉ thu tiền phòng những ngày còn lại của kỳ sau (10/4 → 30/4 = 21 ngày), dựa vào dòng tiền phòng đã thu (`meta.rent`, `meta.to`).
- Làm tròn thêm lựa chọn `line_thousand`: làm tròn **từng dòng** đến 1.000đ, nửa lên (migration 0006). Hai lựa chọn cũ giữ nguyên.

## Ghi chú
Tiền là int/BIGINT, cấm float. Mỗi thay đổi công thức phải có test.
