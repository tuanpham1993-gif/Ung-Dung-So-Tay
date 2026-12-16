# F09 – Trang người thuê

| | |
|---|---|
| Người làm | Tuấn |
| Nhánh | `feature/f09-trang-nguoi-thue` (tách từ `develop`, PR vào `develop`) |
| Đợt | 4 (xem `docs/PHAN-CONG.md` mục 3) |
| Trạng thái | Chưa bắt đầu |
| Yêu cầu | FR-TEN-01..04 |
| Quy tắc nghiệp vụ | — |
| Skill gợi ý | sotay-auth-permission, sotay-room-billing |

## Mục tiêu
Màn riêng cho người thuê: chỉ phòng mình, xem hóa đơn, quét QR, lịch sử.

## Công việc
Người làm tính năng tự tick trong PR của mình.

### Database
_Không có việc ở nhóm này._

### Backend
- [ ] FR-TEN-01 API trang chủ người thuê, chỉ theo room_id của lượt thuê đang hiệu lực
- [ ] FR-TEN-02 hóa đơn chi tiết: chỉ số cũ/mới, từng khoản, số ngày tính
- [ ] FR-TEN-03 lịch sử hóa đơn, tải PDF cả năm (nên có)
- [ ] FR-TEN-04 xem tiền cọc và thông tin hợp đồng (nên có)

### Frontend
- [ ] Trang chủ /nguoi-thue chỉ 2 mục: sổ chi tiêu riêng, phòng của mình
- [ ] Màn /nguoi-thue/hoa-don với QR

### Test
- [ ] Test người thuê gọi API phòng khác bị từ chối

## Điểm nối với tính năng khác
Dùng quyền từ F01, hóa đơn từ F07, QR từ F08, sổ riêng từ F04.

## Tiêu chí nghiệm thu (SRS mục 7)
- [ ] Tài khoản p1.long chỉ xem được Phòng 1; gọi API sang phòng khác bị từ chối

## Ghi chú
Giao diện đơn giản, chữ ≥ 16px, nút ≥ 44px.
