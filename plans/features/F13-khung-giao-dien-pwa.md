# F13 – Khung giao diện dùng chung, PWA

| | |
|---|---|
| Người làm | Tuấn |
| Nhánh | `feature/f13-thiet-ke-lai` (tách từ `develop`, PR vào `develop`) |
| Đợt | 1 (xem `docs/PHAN-CONG.md` mục 3) |
| Trạng thái | Chờ review |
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
- [x] manifest.webmanifest và service worker để cài lên màn hình chính (PWA)
- [x] Thiết kế lại theo bảng màu "Bạc hà tươi" (tokens.css), font Be Vietnam Pro, logo chữ kèm biểu tượng ngôi nhà
- [x] Thanh đầu trang theo vai trò: logo về trang chính, nút hiệu ứng, đăng xuất
- [x] Trang chưa có API thật trả 404; trang 404 riêng cho khu chủ nhà, người thuê và chung
- [x] Hiệu ứng theo ngày có nút bật/tắt: bong bóng, Noel, Tết Dương lịch, Tết Nguyên Đán kèm con giáp
- [x] Trang người thuê và quản trị tối giản (chỉ chức năng thật) thay cho bản demo dữ liệu giả
- [x] Sửa bản build production thiếu lớp Tailwind
- [ ] Bộ thành phần còn thiếu: bảng, hộp thoại
- [ ] Kiểm tra trên Chrome Android và Safari iPhone

### Test
- [x] Test âm lịch và chọn hiệu ứng theo ngày (`npm test`, `src/features/effects/lib/season.test.ts`)
- [ ] Kiểm tra thủ công: việc chính xong trong tối đa 3 thao tác

## Điểm nối với tính năng khác
Mọi tính năng frontend dùng lại bộ này.

## Tiêu chí nghiệm thu (SRS mục 7)
- [ ] Chạy trên Chrome (Android) và Safari (iPhone), cài được dạng PWA
- [ ] Trang mở dưới 2 giây trên mạng 4G

## Cách làm (thiết kế lại, 16/12/2026)
- **Màu:** chỉ khai báo trong `src/styles/tokens.css`, hai lớp: màu gốc (`--mint-700`…) và vai trò (`--brand`, `--accent`, `--muted`…). Component chỉ dùng vai trò, qua class chung hoặc Tailwind (`bg-brand`, `text-muted`, `border-line`).
- **Độ tương phản (WCAG AA):** chữ chính #10241C trên nền 15.5:1; #0F7A57 trên trắng 5.3:1. Màu nhấn #FF8A65 chỉ 2.3:1 trên trắng nên **không dùng làm chữ**; chữ màu nhấn dùng `--accent-text` #B4461F (5.5:1), chữ trên nền nhấn dùng màu chữ chính (7:1).
- **Hiệu ứng:** một `<canvas>` cố định ở `app/layout.tsx`, nằm dưới nội dung (z-index âm, nền đặt ở `html`), không nhận bấm, `aria-hidden`. Ngày tính theo giờ Việt Nam; âm lịch theo thuật toán Hồ Ngọc Đức, không gọi dịch vụ ngoài.
  - Ngày thường: bong bóng mờ. Noel 20–26/12: bông tuyết. Tết Dương lịch 31/12–2/1: pháo hoa. Tết Nguyên Đán 23 tháng Chạp – mùng 7: pháo hoa đỏ vàng và lời chúc kèm con giáp (2027: 30/1–12/2, Đinh Mùi, con dê).
  - Xem thử mùa khác: thêm `?hieu-ung=noel` (hoặc `tet-duong-lich`, `tet-nguyen-dan`, `binh-thuong`) vào địa chỉ.
- **Tình huống lỗi đã tính:** máy đặt giảm chuyển động → mặc định tắt; Safari riêng tư chặn localStorage → không lỗi, chỉ không nhớ lựa chọn; giờ máy sai múi → vẫn lấy ngày Việt Nam; mở app qua nửa đêm → tính lại mỗi phút và khi quay lại tab; tab ẩn → dừng vẽ cho đỡ pin; dựng ở máy chủ chưa biết lựa chọn → không vẽ gì để tránh lệch khi hydrate; tháng Chạp nhuận → mốc 23 tính theo tháng ngay trước Tết; service worker còn giữ CSS cũ → đổi tên bộ nhớ đệm sang `v3`.

## Trang chủ hai sổ tay (thêm 16/12/2026, anh Tuấn duyệt ảnh demo)
- [x] `/chu-nha` là trang chủ: thẻ lớn "Sổ tay cho thuê" và "Sổ tay chi tiêu". Chủ nhà chưa thiết lập nhà → nút "Bắt đầu" vào đăng ký nhà; đã thiết lập (hoặc là người nhà) → vào `/chu-nha/cho-thue` (lối vào phòng, thiết lập cũ). Sổ tay chi tiêu dẫn tới `/chu-nha/chi-tieu` (404 tới F04).
- [x] Test chọn đường dẫn và tên gọi (`book-status.test.ts`)

## Ghi chú
Quy tắc CSS: frontend/src/styles/README.md.
