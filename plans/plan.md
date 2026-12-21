# Kế hoạch – Sổ tay tài chính gia đình

Kế hoạch theo từng tính năng. Thứ tự làm và điểm nối: `docs/PHAN-CONG.md`. Dự án do một người làm (Tuấn). Yêu cầu: SRS và BA trong `docs/`.

## Cách dùng
1. Trước khi làm một tính năng, đọc file `features/Fxx-*.md` tương ứng và các FR/BR trong đó.
2. Tạo nhánh theo tên ghi trong file, từ `develop`. Mỗi tính năng một nhánh; không gộp nhiều phần việc không liên quan.
3. Làm xong việc nào thì tick `[x]` ngay trong PR của chính việc đó, và cập nhật cột Trạng thái.
4. PR vào `develop`. Chỉ khi nghiệm thu xong mọi thứ mới mở PR từ `develop` vào `main`.

Trạng thái dùng 4 giá trị: Chưa bắt đầu, Đang làm, Chờ review, Xong.

## 14 tính năng

| Mã | Tính năng | Người làm | Đợt | Trạng thái | Việc xong | Nhánh |
|---|---|---|---|---|---|---|
| [F01](features/F01-tai-khoan-phan-quyen.md) | Tài khoản và phân quyền | Tuấn | 1 | Đang làm | 11/19 | `feature/f01-tai-khoan-phan-quyen` |
| [F02](features/F02-thiet-lap-nha.md) | Thiết lập nhà | Tuấn | 2 | Xong | 26/26 | `feature/f02-dang-ky-nha` |
| [F03](features/F03-nguoi-thue-tra-phong.md) | Người thuê, trả phòng, hoàn cọc, du di | Tuấn | 3, 5 | Đang làm | 15/16 | `feature/f03-nguoi-thue-tra-phong` |
| [F04](features/F04-so-chi-tieu.md) | Sổ chi tiêu (hộ và người thuê) | Tuấn | 4 | Chưa bắt đầu | 0/10 | `feature/f04-so-chi-tieu` |
| [F05](features/F05-bao-cao-xuat-excel.md) | Báo cáo, xuất Excel | Tuấn | 6 | Chưa bắt đầu | 0/4 | `feature/f05-bao-cao-xuat-excel` |
| [F06](features/F06-du-lieu-nha-mau.md) | Dữ liệu nhà mẫu (seed) | Tuấn | 2 | Đang làm | 2/4 | `feature/f06-du-lieu-nha-mau` |
| [F07](features/F07-hoa-don-thang.md) | Hóa đơn tháng | Tuấn | 3 | Đang làm | 15/15 | `feature/f07-hoa-don-thang` |
| [F08](features/F08-thanh-toan.md) | Thanh toán, VietQR, webhook | Tuấn | 4 | Đang làm | 6/13 | `feature/f08-thanh-toan` |
| [F09](features/F09-trang-nguoi-thue.md) | Trang người thuê | Tuấn | 5 | Chưa bắt đầu | 0/7 | `feature/f09-trang-nguoi-thue` |
| [F10](features/F10-thong-bao-nhac-no.md) | Thông báo, nhắc nợ | Tuấn | 5 | Chưa bắt đầu | 0/7 | `feature/f10-thong-bao-nhac-no` |
| [F11](features/F11-goi-dung-thu.md) | Gói, dùng thử | Tuấn | 6 | Chưa bắt đầu | 0/9 | `feature/f11-goi-dung-thu` |
| [F12](features/F12-trang-quan-tri.md) | Trang quản trị hệ thống | Tuấn | 6 | Chưa bắt đầu | 0/11 | `feature/f12-trang-quan-tri` |
| [F13](features/F13-khung-giao-dien-pwa.md) | Khung giao diện dùng chung, PWA | Tuấn | 1 | Đang làm | 12/16 | `feature/f13-trang-chu-hai-so` |
| [F14](features/F14-ha-tang.md) | Hạ tầng: Docker, CI, sao lưu, triển khai | Tuấn | 1-6 | Đang làm | 4/7 | `feature/f14-ha-tang` |

"Việc xong" đếm các ô tick trong mục "Công việc" của file tính năng; cập nhật khi tick. Đối chiếu lại với code thật ngày 16/12/2026.

## Phụ thuộc chính
- F01 (quyền) và F02 (cấu hình nhà) là nền cho mọi tính năng còn lại.
- F03 (lượt thuê) cần F02; F07 (hóa đơn) cần F02 và F03.
- F08 (thanh toán) cần F07; F04 (sổ chi tiêu) nhận tiền từ F08.
- F09 (trang người thuê) cần F01, F07, F08, F04.
- F11 (gói) gắn vào đăng ký của F01; F12 (quản trị) cần F11.
- F13 và F14 chạy song song từ đợt 1.

## Mốc nghiệm thu
- Hóa đơn mẫu P3 ra đúng 3.692.000đ (đợt 3).
- Đủ MVP: mọi yêu cầu "Phải có" ở SRS mục 7 (đợt 4).
- Chạy hết tiêu chí nghiệm thu SRS mục 7, sau đó PR `develop` vào `main` (đợt 5).

## Đang làm
- 17/12/2026: develop đã có luồng mới sau đăng nhập (trang chủ 2 sổ, đăng ký nhà 3 bước, PR #21–#24). Đang làm: F08 thu tiền mặt + bảng thu của kỳ (FR-ROOM-01). Còn của F08: VietQR, webhook.

## Vấn đề còn mở
- `require_room_access` trong `backend/app/api/deps.py` vẫn là `NotImplementedError`; cần làm cùng F03 trước khi có trang người thuê (F09).
- Trang chưa có API thật đang trả 404 (F13, 16/12/2026), làm thật ở tính năng ghi trong ngoặc: `/chu-nha/tra-phong` (F03); `/chu-nha/chi-tieu`, `/nguoi-thue/chi-tieu` (F04); `/chu-nha/bao-cao` (F05); `/nguoi-thue/hoa-don` (F09); `/chu-nha/thong-bao` (F10); `/chu-nha/goi` (F11); `/chu-nha/thiet-lap/nha-nguyen-can`, `/chu-nha/thiet-lap/chung-cu-mini` (F02, kiểu nhà làm sau). `/nguoi-thue` và `/quan-tri` là trang tài khoản tối giản (lời chào, đổi mật khẩu) cho đến F09, F12. Bản demo dữ liệu giả cũ đã xóa, xem lại trong lịch sử git (commit `b2464f5`).
- Trang 404 nằm trong khu đã đăng nhập (`/chu-nha/...`) trả mã HTTP 200 kèm `noindex` vì layout kiểm tra đăng nhập ở trình duyệt (Next.js stream trước khi biết 404). Không ảnh hưởng người dùng; app riêng tư nên không cần sửa.
- Danh mục địa giới lấy từ gói npm `vietnam-address-database` (MIT) vì trang danhmuchanhchinh.gso.gov.vn bị chặn trong máy ảo; nên đối chiếu lại với danh mục chính thức khi có dịp. Hai chủ khác nhau cùng địa chỉ đang cho phép kèm ghi nhật ký (anh Tuấn có thể đổi thành chặn).
- Tiêu chí "tạo hộ 10 phòng trong tối đa 15 phút" (F02) cần thử bằng tay trên điện thoại.
- Đề xuất: thêm trường `code` (mã lỗi máy đọc được, ví dụ `PHONG_DANG_CO_NGUOI`) vào phản hồi lỗi của `AppError`, để giao diện xử lý từng lỗi mà không dựa vào câu chữ. Cần chủ dự án duyệt.
- Tên tiếng Anh của app: **NestBook** (chốt 16/12/2026); trong app vẫn hiện "Sổ tay Nhà mình". Con giáp mới có hình vẽ cho năm Mùi (dê), các năm khác còn emoji.
- FR-ROOM-01 (F07, 17/12/2026, chờ chốt): hóa đơn cuối kỳ có cộng vào tổng phải thu của kỳ không (đề xuất: không, vì tất toán bằng cọc); màn tình hình thu tiền đặt ở `/chu-nha/thanh-toan` hay trong "Phòng và người thuê".
- F07 bản 1.1: PR 1–5 xong (F07 bản 1.1 hoàn tất phần giao diện). Hiện ngày chốt chỉ để hiển thị và nhắc: kỳ tiền vẫn là tháng lịch, chưa có chỗ nào dùng ngày chốt để cắt kỳ điện nước. Đồng hồ dùng chung vẫn chia cả tháng kể cả người mới vào. Tất toán trả phòng chưa trừ hóa đơn đã gửi mà chưa trả, kể cả hóa đơn vào ở có cọc (F03/F08). Chưa thử `downgrade` của migration `0010` và `0011`.
- Cài đặt hoàn cọc (22/12/2026): chủ dự án chọn mức trừ cọc khi báo trước chưa đủ ngày là 20/50/70/100%, nhưng BA BR-24 chỉ có 100/50/20 và mức 50/20 chủ nhà chọn lúc trả phòng kèm lý do. Giao diện đã theo yêu cầu (có 70%); backend chấp nhận 0–100 nên chạy được. Cần cập nhật BA mục BR-24 và SRS cho khớp, hoặc bỏ mức 70%.
- F08 VietQR: bộ giới hạn số lần gọi của đường công khai `/api/v1/public/invoices/{token}` đếm theo `request.client.host`. Khi triển khai sau proxy phải bật `--proxy-headers` và `--forwarded-allow-ips` đúng địa chỉ proxy (F14), nếu không mọi người thuê dùng chung một hạn mức. Bộ đếm nằm trong bộ nhớ từng tiến trình. Chưa quét thử mã QR bằng app ngân hàng thật: chủ dự án tự thử với số tiền nhỏ.

## Nhật ký
- 2026-12-16: Bộ nhận diện: logo ngôi nhà ôm cuốn sổ, biểu tượng PWA tách bản thường và maskable, apple-touch-icon, favicon bản gọn, hình con dê Đinh Mùi 2027 cho lời chúc Tết. Tên tiếng Anh NestBook.
- 2026-12-16: F13 thiết kế lại theo bảng màu "Bạc hà tươi", font Be Vietnam Pro, logo chữ kèm ngôi nhà; hiệu ứng theo ngày có nút tắt (âm lịch tính tại máy, có test); trang chưa xong trả 404. Sửa lỗi bản build production không có lớp Tailwind (`next build --webpack` bỏ qua Tailwind, chuyển về `next build`).
- 2026-12-16: Dự án chuyển sang một người làm (Tuấn nhận cả phần của Lợi). Gộp các nhánh F02, F03, F13 rời rạc vào `chore/thiet-lap-ai`; SRS và BA chuyển sang markdown; AGENTS.md thành file luật gốc; CI chạy test trên Postgres. 100 test qua (47 nhanh + 53 trên Postgres).

