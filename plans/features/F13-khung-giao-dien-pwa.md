# F13 – Khung giao diện dùng chung, PWA

| | |
|---|---|
| Người làm | Tuấn |
| Nhánh | `feature/f13-khung-giao-dien-pwa` (tách từ `develop`, PR vào `develop`) |
| Đợt | 1 (xem `docs/PHAN-CONG.md` mục 3) |
| Trạng thái | Đang làm |
| Yêu cầu | NFR-02, NFR-03 |
| Quy tắc nghiệp vụ | — |
| Skill gợi ý | — |

## Mục tiêu
Bộ thành phần và CSS dùng chung, chạy tốt trên điện thoại, cài được dạng PWA, tiếng Việt, chữ ≥ 16px, nút ≥ 44px.

## Công việc
Người làm tính năng tự tick trong PR của mình.

### Database
_Không có việc ở nhóm này._

### Backend
_Không có việc ở nhóm này._

### Frontend
- [x] CSS dùng chung tách riêng trong src/styles (tokens, base, buttons, forms, surfaces, layout)
- [x] Thành phần dùng chung: FormField, SubmitButton, PasswordField
- [x] Trang chủ theo CSS Module riêng của tính năng
- [ ] manifest.webmanifest và service worker để cài lên màn hình chính (PWA)
- [ ] Bộ thành phần còn thiếu: bảng, hộp thoại, thanh điều hướng theo vai trò
- [ ] Kiểm tra trên Chrome Android và Safari iPhone

### Test
- [ ] Kiểm tra thủ công: việc chính xong trong tối đa 3 thao tác

## Điểm nối với tính năng khác
Mọi tính năng frontend dùng lại bộ này.

## Tiêu chí nghiệm thu (SRS mục 7)
- [ ] Chạy trên Chrome (Android) và Safari (iPhone), cài được dạng PWA
- [ ] Trang mở dưới 2 giây trên mạng 4G

## Ghi chú
Quy tắc CSS: frontend/src/styles/README.md.
