# F05 – Báo cáo, xuất Excel

| | |
|---|---|
| Người làm | Tuấn |
| Nhánh | `feature/f05-bao-cao-xuat-excel` (tách từ `develop`, PR vào `develop`) |
| Đợt | 4 (xem `docs/PHAN-CONG.md` mục 3) |
| Trạng thái | Chưa bắt đầu |
| Yêu cầu | FR-REP-01, FR-REP-02 |
| Quy tắc nghiệp vụ | — |
| Skill gợi ý | — |

## Mục tiêu
Xuất toàn bộ dữ liệu của hộ ra Excel và báo cáo năm.

## Công việc
Người làm tính năng tự tick trong PR của mình.

### Database
_Không có việc ở nhóm này._

### Backend
- [ ] FR-REP-01 xuất Excel: phòng, hóa đơn, thanh toán, thu chi
- [ ] FR-REP-02 báo cáo năm: thu nhập cho thuê, chi phí sửa chữa (nên có)

### Frontend
- [ ] Màn báo cáo /chu-nha/bao-cao với nút tải file

### Test
- [ ] Test file xuất đủ các sheet và số tiền khớp

## Điểm nối với tính năng khác
Đọc dữ liệu từ F03, F04, F07, F08.

## Tiêu chí nghiệm thu (SRS mục 7)
- [ ] Xuất Excel đủ phòng, hóa đơn, thanh toán, thu chi

## Ghi chú
Chỉ xuất dữ liệu của hộ người gọi.
