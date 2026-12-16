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
| [F02](features/F02-thiet-lap-nha.md) | Thiết lập nhà | Tuấn | 2 | Chờ review | 17/17 | `feature/f02-thiet-lap-nha` |
| [F03](features/F03-nguoi-thue-tra-phong.md) | Người thuê, trả phòng, hoàn cọc, du di | Tuấn | 3, 5 | Đang làm | 15/16 | `feature/f03-nguoi-thue-tra-phong` |
| [F04](features/F04-so-chi-tieu.md) | Sổ chi tiêu (hộ và người thuê) | Tuấn | 4 | Chưa bắt đầu | 0/10 | `feature/f04-so-chi-tieu` |
| [F05](features/F05-bao-cao-xuat-excel.md) | Báo cáo, xuất Excel | Tuấn | 6 | Chưa bắt đầu | 0/4 | `feature/f05-bao-cao-xuat-excel` |
| [F06](features/F06-du-lieu-nha-mau.md) | Dữ liệu nhà mẫu (seed) | Tuấn | 2 | Đang làm | 2/4 | `feature/f06-du-lieu-nha-mau` |
| [F07](features/F07-hoa-don-thang.md) | Hóa đơn tháng | Tuấn | 3 | Đang làm | 14/15 | `feature/f07-hoa-don-thang` |
| [F08](features/F08-thanh-toan.md) | Thanh toán, VietQR, webhook | Tuấn | 4 | Chưa bắt đầu | 0/10 | `feature/f08-thanh-toan` |
| [F09](features/F09-trang-nguoi-thue.md) | Trang người thuê | Tuấn | 5 | Chưa bắt đầu | 0/7 | `feature/f09-trang-nguoi-thue` |
| [F10](features/F10-thong-bao-nhac-no.md) | Thông báo, nhắc nợ | Tuấn | 5 | Chưa bắt đầu | 0/7 | `feature/f10-thong-bao-nhac-no` |
| [F11](features/F11-goi-dung-thu.md) | Gói, dùng thử | Tuấn | 6 | Chưa bắt đầu | 0/9 | `feature/f11-goi-dung-thu` |
| [F12](features/F12-trang-quan-tri.md) | Trang quản trị hệ thống | Tuấn | 6 | Chưa bắt đầu | 0/11 | `feature/f12-trang-quan-tri` |
| [F13](features/F13-khung-giao-dien-pwa.md) | Khung giao diện dùng chung, PWA | Tuấn | 1 | Đang làm | 4/7 | `feature/f13-khung-giao-dien-pwa` |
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
- Nhánh `chore/thiet-lap-ai`: gộp các nhánh thiết lập nhà (F02), người thuê vào ở (F03), giao diện (F13) vào một chỗ; thống nhất luật, CI, cấu hình Claude Code. Sau khi gộp vào `develop`, tiếp theo là F03 (phần còn lại) và F07.

## Vấn đề còn mở
- Kỳ tính tiền chạy theo ngày chốt của hộ (F07, đã chốt 16/12/2026), khác ví dụ tháng lịch trong BA mục 5.6; cần cập nhật BA cho khớp.
- `require_room_access` trong `backend/app/api/deps.py` vẫn là `NotImplementedError`; cần làm cùng F03 trước khi có trang người thuê (F09).
- Trang `/chu-nha` của bản demo (dữ liệu giả, `frontend/src/components/demo/`) đã được thay bằng trang thật có lối vào thiết lập nhà; các trang demo khác (hóa đơn, thanh toán, người thuê) vẫn dùng dữ liệu giả cho đến khi làm F07–F09.
- Tiêu chí "tạo hộ 10 phòng trong tối đa 15 phút" (F02) cần thử bằng tay trên điện thoại.
- Đề xuất: thêm trường `code` (mã lỗi máy đọc được, ví dụ `PHONG_DANG_CO_NGUOI`) vào phản hồi lỗi của `AppError`, để giao diện xử lý từng lỗi mà không dựa vào câu chữ. Cần chủ dự án duyệt.
- Thiết kế lại giao diện (F13): chờ chốt bảng màu, tên app và hiệu ứng theo ngày (canvas đề xuất ngày 16/12/2026). Sau khi chốt: các trang chưa có API thật chuyển sang 404.

## Nhật ký
- 2026-12-16: Dự án chuyển sang một người làm (Tuấn nhận cả phần của Lợi). Gộp các nhánh F02, F03, F13 rời rạc vào `chore/thiet-lap-ai`; SRS và BA chuyển sang markdown; AGENTS.md thành file luật gốc; CI chạy test trên Postgres. 100 test qua (47 nhanh + 53 trên Postgres).

