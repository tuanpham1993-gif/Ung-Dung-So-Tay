# F06 – Dữ liệu nhà mẫu (seed)

| | |
|---|---|
| Người làm | Tuấn |
| Nhánh | `feature/f06-du-lieu-nha-mau` (tách từ `develop`, PR vào `develop`) |
| Đợt | 2 (xem `docs/PHAN-CONG.md` mục 3) |
| Trạng thái | Chưa bắt đầu |
| Yêu cầu | SRS mục 7 (tiêu chí nghiệm thu) |
| Quy tắc nghiệp vụ | — |
| Skill gợi ý | sotay-database-schema |

## Mục tiêu
Nhà mẫu 10 phòng và một nhà khác hẳn để thử khung chung, phục vụ nghiệm thu.

## Công việc
Người làm tính năng tự tick trong PR của mình.

### Database
_Không có việc ở nhóm này._

### Backend
- [x] Script seed nhà mẫu: 4 lầu, 10 phòng, P8 và P10 là người nhà
- [x] Script seed nhà thứ hai: dãy trọ 1 tầng, 12 phòng, không đồng hồ nước, nước 100.000đ/người
- [ ] Tài khoản mẫu, gồm p1.long cho người thuê Phòng 1

### Frontend
_Không có việc ở nhóm này._

### Test
- [ ] Test seed chạy lặp lại không lỗi

## Điểm nối với tính năng khác
Dùng bởi mọi tính năng khi nghiệm thu.

## Tiêu chí nghiệm thu (SRS mục 7)
- [x] Hóa đơn mẫu của P3 (92 số điện theo đơn giá cố định, 5 khối nước, 2 xe máy) ra đúng 3.692.000đ
- [ ] Phòng người nhà không sinh hóa đơn

## Ghi chú
Giá trị của nhà mẫu chỉ nằm trong dữ liệu seed, không nằm trong code ứng dụng.
