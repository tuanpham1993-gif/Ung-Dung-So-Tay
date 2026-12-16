# F12 – Trang quản trị hệ thống

| | |
|---|---|
| Người làm | Tuấn |
| Nhánh | `feature/f12-trang-quan-tri` (tách từ `develop`, PR vào `develop`) |
| Đợt | 5 (xem `docs/PHAN-CONG.md` mục 3) |
| Trạng thái | Chưa bắt đầu |
| Yêu cầu | FR-ADM-01..10, FR-SUB-05 |
| Quy tắc nghiệp vụ | BR-23 |
| Skill gợi ý | sotay-auth-permission, sotay-room-billing |

## Mục tiêu
Trang riêng cho quản trị hệ thống: xem hộ, gói, tiền gói; kích hoạt tay, đối soát, nhật ký; không xem dữ liệu nghiệp vụ của hộ.

## Công việc
Người làm tính năng tự tick trong PR của mình.

### Database
- [ ] Bảng plans và nhật ký quản trị (audit_logs có lý do)

### Backend
- [ ] FR-ADM-01 chỉ is_system_admin vào được, tách khỏi quyền trong hộ
- [ ] FR-ADM-02 tổng quan: số hộ theo trạng thái, doanh thu gói, hộ sắp hết hạn
- [ ] FR-ADM-03 danh sách và chi tiết hộ (BR-23: không lộ sổ chi tiêu, hóa đơn phòng, người thuê)
- [ ] FR-ADM-04 kích hoạt hoặc gia hạn gói bằng tay, bắt buộc ghi lý do
- [ ] FR-ADM-05 đối soát tiền gói, khớp tay
- [ ] FR-ADM-06 nhật ký quản trị
- [ ] FR-ADM-07..09 đặt lại mật khẩu chủ nhà, bảng giá gói, doanh thu (nên có)

### Frontend
- [ ] Màn tổng quan, danh sách hộ, chi tiết hộ, doanh thu, bảng giá, nhật ký trong /quan-tri (mọi thao tác bắt nhập lý do)

### Test
- [ ] Test quản trị gọi API sổ chi tiêu, hóa đơn phòng, người thuê bị từ chối
- [ ] Test chủ nhà gọi API quản trị bị từ chối

## Điểm nối với tính năng khác
Dùng gói từ F11, quyền từ F01.

## Tiêu chí nghiệm thu (SRS mục 7)
- [ ] Quản trị kích hoạt tay gói Tiện lợi 3 tháng cho một hộ: ngày hết hạn đúng, nhật ký ghi người làm và lý do
- [ ] Quản trị mở chi tiết một hộ: không thấy sổ chi tiêu, hóa đơn tiền phòng, thông tin người thuê; gọi API các phần đó bị từ chối
- [ ] Tài khoản chủ nhà gọi API trang quản trị bị từ chối

## Ghi chú
Chưa làm giao diện quản trị theo yêu cầu hiện tại; bản demo từng dựng đã gỡ khỏi PR #1.
