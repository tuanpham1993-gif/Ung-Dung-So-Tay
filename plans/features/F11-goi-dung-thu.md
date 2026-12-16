# F11 – Gói, dùng thử

| | |
|---|---|
| Người làm | Tuấn |
| Nhánh | `feature/f11-goi-dung-thu` (tách từ `develop`, PR vào `develop`) |
| Đợt | 2 (xem `docs/PHAN-CONG.md` mục 3) |
| Trạng thái | Chưa bắt đầu |
| Yêu cầu | FR-SUB-01..04 |
| Quy tắc nghiệp vụ | — |
| Skill gợi ý | sotay-room-billing, sotay-database-schema |

## Mục tiêu
Hộ mới dùng thử 1 tháng gói Tiện lợi, mua gói 1/3/6/12 tháng, hết hạn có ân hạn rồi về gói Miễn phí và giữ dữ liệu.

## Công việc
Người làm tính năng tự tick trong PR của mình.

### Database
- [ ] Migration: subscriptions, subscription_payments, plans

### Backend
- [ ] FR-SUB-01 mở dùng thử khi đăng ký (gắn vào F01 register, thay TODO trong auth_service)
- [ ] FR-SUB-02 số ngày còn lại, nhắc 10 ngày, 3 ngày, ngày cuối
- [ ] FR-SUB-03 chọn gói, thanh toán VietQR, tự kích hoạt qua webhook
- [ ] FR-SUB-04 hết hạn: 7 ngày ân hạn, về Miễn phí, khóa tính năng trả phí, giữ dữ liệu
- [ ] `subscription_service.has_feature(household_id, feature)` (điểm nối cho tính năng khác)

### Frontend
- [ ] Màn gói /chu-nha/goi: ngày dùng thử, chọn gói, thanh toán

### Test
- [ ] Test hết dùng thử về Miễn phí, dữ liệu còn nguyên
- [ ] Test ân hạn 7 ngày và has_feature

## Điểm nối với tính năng khác
Cung cấp cho tính năng khác: `has_feature`. Dùng webhook của F08.

## Tiêu chí nghiệm thu (SRS mục 7)
- [ ] Hết dùng thử thì về gói Miễn phí, dữ liệu còn nguyên
