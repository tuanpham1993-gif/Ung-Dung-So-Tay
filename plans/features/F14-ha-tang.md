# F14 – Hạ tầng: Docker, CI, sao lưu, triển khai

| | |
|---|---|
| Người làm | Tuấn |
| Nhánh | `feature/f14-ha-tang` (tách từ `develop`, PR vào `develop`) |
| Đợt | 1-5 (xem `docs/PHAN-CONG.md` mục 3) |
| Trạng thái | Chưa bắt đầu |
| Yêu cầu | NFR-06, NFR-09, NFR-10 |
| Quy tắc nghiệp vụ | — |
| Skill gợi ý | — |

## Mục tiêu
Chạy bằng Docker, CI chạy test, sao lưu hằng ngày, triển khai thử rồi lên VPS.

## Công việc
Người làm tính năng tự tick trong PR của mình.

### Database
- [ ] Sao lưu PostgreSQL hằng ngày, giữ 30 bản, khôi phục trong 4 giờ (NFR-06)

### Backend
- [x] docker compose up chạy được backend, frontend, PostgreSQL
- [x] CI: chạy lint và pytest cho mọi PR vào develop
- [x] Quy ước biến môi trường, không đưa .env vào git
- [ ] Triển khai thử trên gói miễn phí, sau đó VPS

### Frontend
- [x] CI: chạy lint và build frontend

### Test
- [ ] Thử khôi phục bản sao lưu

## Điểm nối với tính năng khác
Mọi tính năng phụ thuộc CI xanh trước khi gộp.

## Tiêu chí nghiệm thu (SRS mục 7)
- [ ] Một VPS nhỏ phục vụ tối thiểu 500 hộ (NFR-10)
- [ ] Sao lưu tự động hằng ngày, khôi phục trong tối đa 4 giờ
