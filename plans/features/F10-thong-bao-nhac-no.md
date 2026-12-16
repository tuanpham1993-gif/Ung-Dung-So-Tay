# F10 – Thông báo, nhắc nợ

| | |
|---|---|
| Người làm | Tuấn |
| Nhánh | `feature/f10-thong-bao-nhac-no` (tách từ `develop`, PR vào `develop`) |
| Đợt | 4 (xem `docs/PHAN-CONG.md` mục 3) |
| Trạng thái | Chưa bắt đầu |
| Yêu cầu | FR-ROOM-08 |
| Quy tắc nghiệp vụ | — |
| Skill gợi ý | sotay-database-schema |

## Mục tiêu
Nhắc gửi hóa đơn, nhắc nợ, nhắc nhập hóa đơn điện lực bằng thông báo trong app.

## Công việc
Người làm tính năng tự tick trong PR của mình.

### Database
- [ ] Migration: notifications

### Backend
- [ ] `notification_service.send(user_id, type, content)` (điểm nối cho tính năng khác)
- [ ] Nhắc phòng chưa đóng theo ngày nhắc của hộ
- [ ] Nhắc nhập hóa đơn điện lực theo ngày cài đặt
- [ ] Đánh dấu đã đọc

### Frontend
- [ ] Chuông thông báo và danh sách thông báo

### Test
- [ ] Test sinh nhắc đúng ngày và không nhắc phòng đã đóng

## Điểm nối với tính năng khác
Cung cấp cho tính năng khác: `notification_service.send`.

## Tiêu chí nghiệm thu (SRS mục 7)
- [ ] Phòng chưa đóng nhận nhắc đúng ngày cài đặt
