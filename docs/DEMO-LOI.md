# Demo phần Lợi – hóa đơn, thu tiền và người thuê

Ngày cập nhật: 14/12/2026

Nhánh nguồn: `loi-pwa-demo`; bản tích hợp được đưa vào `develop`.

Trạng thái: demo giao diện mobile dùng dữ liệu mẫu, chưa ghi dữ liệu thật.

## 1. Phạm vi đã dựng

- Khung PWA mobile, font Be Vietnam Pro, chữ thân từ 16px và vùng bấm tối thiểu 44px.
- Màu giao diện theo hướng Zalo: xanh `#0068FF`, nền trắng và xám xanh nhạt.
- Nhập chỉ số điện, số người tính nước và tệp hóa đơn điện lực (FR-ROOM-03, 11).
- Xem trước hóa đơn, công thức chi tiết và mô phỏng gửi qua Zalo (FR-ROOM-01, 04).
- Danh sách chưa thu/đã thu/chờ khớp; nút nhắc Zalo và "Đã thu" (FR-ROOM-05..07).
- Trang người thuê, chi tiết hóa đơn và VietQR minh họa (FR-TEN-01..04).
- Trung tâm thông báo, nhắc nợ và bật/tắt nhắc tự động (FR-ROOM-08).
- Gói dùng thử, chọn gói và trang quản trị hệ thống (FR-SUB-01..05).
- Manifest, service worker, Docker frontend production và CI lint/typecheck/build.

## 2. Đường dẫn demo

| Màn hình | URL |
|---|---|
| Đăng nhập khung dùng chung | `/dang-nhap` |
| Tổng quan chủ nhà | `/chu-nha` |
| Nhập chỉ số | `/chu-nha/chi-so` |
| Xem/gửi hóa đơn | `/chu-nha/hoa-don` |
| Thu tiền và đối soát | `/chu-nha/thanh-toan` |
| Thông báo/nhắc nợ | `/chu-nha/thong-bao` |
| Gói sử dụng | `/chu-nha/goi` |
| Trang người thuê | `/nguoi-thue` |
| Hóa đơn và VietQR người thuê | `/nguoi-thue/hoa-don` |
| Quản trị hệ thống | `/quan-tri` |

Màn đăng nhập giữ luồng API xác thực thật của Tuấn và được bọc bằng giao diện mobile màu Zalo. Các màn nghiệp vụ phía sau hiện vẫn dùng dữ liệu mẫu để trình diễn.

## 3. Dữ liệu và an toàn demo

- Các số phòng, người thuê, chỉ số và số tiền nằm trong `frontend/src/lib/demo-data.ts` và chỉ dùng để trình diễn.
- Mã QR trên màn hình là hình minh họa, có nhãn **không dùng để chuyển tiền thật**.
- Các nút "Gửi qua Zalo", "Đã thu", "Gán cho phòng" và đăng ký gói chỉ đổi trạng thái trên trình duyệt, không gọi dịch vụ ngoài.
- Trang quản trị không có đường dẫn đọc sổ chi tiêu của hộ.

## 4. Điểm nối API cần thống nhất với Tuấn

Lợi sẽ nối giao diện sau khi model/migration và dependency quyền của Tuấn sẵn sàng:

| Chức năng | API dự kiến | Quyền |
|---|---|---|
| Lấy hóa đơn để hiển thị/QR | `GET /api/v1/billing/invoices/{id}` | thành viên hộ hoặc người thuê đúng phòng |
| Lưu chỉ số | `POST /api/v1/billing/periods/{id}/meter-readings` | `require_can_edit` |
| Tạo/gửi hóa đơn | `POST /api/v1/billing/periods/{id}/invoices` | `require_can_edit` |
| Ghi nhận đã thu | `POST /api/v1/payments` | `require_can_edit` |
| Webhook đối soát | `POST /api/v1/webhooks/bank-transactions` | xác minh chữ ký webhook |
| Trang người thuê | `GET /api/v1/tenant-portal/me` | người thuê có lượt thuê hiệu lực |
| Gửi nhắc nợ | `POST /api/v1/notifications/reminders` | `require_can_edit` |
| Xem/chọn gói | `GET/POST /api/v1/subscriptions` | chủ hộ |

Mọi API nghiệp vụ phải lấy `household_id` từ người gọi, không nhận tùy ý từ request. Tiền là số nguyên đồng; công thức tiền phải có unit test trước khi nối dữ liệu thật.

## 5. Chạy và kiểm tra

```bash
cd frontend
npm ci
npm run dev
```

Kiểm tra trước khi bàn giao:

```bash
npm run lint
npm run typecheck
npm run build
```

Chạy toàn bộ bằng Docker:

```bash
cp .env.example .env
docker compose up --build
```
