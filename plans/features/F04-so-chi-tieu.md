# F04 – Sổ chi tiêu (hộ và người thuê)

| | |
|---|---|
| Người làm | Tuấn |
| Nhánh | `feature/f04-so-chi-tieu` (tách từ `develop`, PR vào `develop`) |
| Đợt | 3 (xem `docs/PHAN-CONG.md` mục 3) |
| Trạng thái | Chưa bắt đầu |
| Yêu cầu | FR-EXP-01..04 (FR-EXP-05, 06 để sau) |
| Quy tắc nghiệp vụ | BR-12 |
| Skill gợi ý | sotay-database-schema |

## Mục tiêu
Sổ thu chi của hộ chủ nhà và sổ riêng của từng người thuê; tiền phòng đã thu tự vào sổ chủ nhà.

## Công việc
Người làm tính năng tự tick trong PR của mình.

### Database
- [ ] Migration: expense_books, categories, transactions

### Backend
- [ ] FR-EXP-01 ghi khoản thu, chi (số tiền, nhóm, ngày, ghi chú, người ghi)
- [ ] FR-EXP-02 `expense_service.add_income_from_room_payment(payment)` (điểm nối cho tính năng khác) (BR-12)
- [ ] FR-EXP-03 tổng quan tháng: thu, chi, còn dư, chi theo nhóm
- [ ] FR-EXP-04 nhóm chi tự đặt, khoản chi định kỳ
- [ ] Phân quyền: sổ người thuê chỉ chủ sổ xem, không suy ra từ quyền chủ nhà

### Frontend
- [ ] Màn sổ chi tiêu của chủ nhà /chu-nha/chi-tieu
- [ ] Màn sổ riêng của người thuê /nguoi-thue/chi-tieu

### Test
- [ ] Test tổng quan tháng
- [ ] Test sổ người thuê không bị chủ nhà xem

## Điểm nối với tính năng khác
Cung cấp cho tính năng khác: `expense_service.add_income_from_room_payment(payment)`.

## Tiêu chí nghiệm thu (SRS mục 7)
- [ ] Tiền phòng đã thu xuất hiện trong sổ chi tiêu của hộ

## Ghi chú
Tiền là số nguyên đồng.
