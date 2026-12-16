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
| [F02](features/F02-thiet-lap-nha.md) | Thiết lập nhà | Tuấn | 2 | Chưa bắt đầu | 0/17 | `feature/f02-thiet-lap-nha` |
| [F03](features/F03-nguoi-thue-tra-phong.md) | Người thuê, trả phòng, hoàn cọc, du di | Tuấn | 3-4 | Chưa bắt đầu | 0/13 | `feature/f03-nguoi-thue-tra-phong` |
| [F04](features/F04-so-chi-tieu.md) | Sổ chi tiêu (hộ và người thuê) | Tuấn | 3 | Chưa bắt đầu | 0/10 | `feature/f04-so-chi-tieu` |
| [F05](features/F05-bao-cao-xuat-excel.md) | Báo cáo, xuất Excel | Tuấn | 4 | Chưa bắt đầu | 0/4 | `feature/f05-bao-cao-xuat-excel` |
| [F06](features/F06-du-lieu-nha-mau.md) | Dữ liệu nhà mẫu (seed) | Tuấn | 2 | Chưa bắt đầu | 0/4 | `feature/f06-du-lieu-nha-mau` |
| [F07](features/F07-hoa-don-thang.md) | Hóa đơn tháng | Tuấn | 3 | Chưa bắt đầu | 0/13 | `feature/f07-hoa-don-thang` |
| [F08](features/F08-thanh-toan.md) | Thanh toán, VietQR, webhook | Tuấn | 4 | Chưa bắt đầu | 0/10 | `feature/f08-thanh-toan` |
| [F09](features/F09-trang-nguoi-thue.md) | Trang người thuê | Tuấn | 4 | Chưa bắt đầu | 0/7 | `feature/f09-trang-nguoi-thue` |
| [F10](features/F10-thong-bao-nhac-no.md) | Thông báo, nhắc nợ | Tuấn | 4 | Chưa bắt đầu | 0/7 | `feature/f10-thong-bao-nhac-no` |
| [F11](features/F11-goi-dung-thu.md) | Gói, dùng thử | Tuấn | 2 | Chưa bắt đầu | 0/9 | `feature/f11-goi-dung-thu` |
| [F12](features/F12-trang-quan-tri.md) | Trang quản trị hệ thống | Tuấn | 5 | Chưa bắt đầu | 0/11 | `feature/f12-trang-quan-tri` |
| [F13](features/F13-khung-giao-dien-pwa.md) | Khung giao diện dùng chung, PWA | Tuấn | 1 | Đang làm | 3/7 | `feature/f13-khung-giao-dien-pwa` |
| [F14](features/F14-ha-tang.md) | Hạ tầng: Docker, CI, sao lưu, triển khai | Tuấn | 1-5 | Chưa bắt đầu | 0/7 | `feature/f14-ha-tang` |

"Việc xong" đếm các ô tick trong file tính năng, tính lúc tạo file; cập nhật khi tick.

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
