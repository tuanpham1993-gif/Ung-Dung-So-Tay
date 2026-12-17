# Thiết kế giao diện máy tính – bản đã duyệt 17/12/2026 (quản trị bổ sung 18/12/2026, chờ duyệt)

Ảnh chụp 17 trang của canvas "Khung giao diện máy tính" (hạng mục 3): <https://claude.ai/artifact/JTdrepmcEWeLxebbrpAqxg>.
Chụp ngày 17/12/2026 từ phiên bản `1797526611-58fa`; 7 trang quản trị chụp lại ngày 18/12/2026 từ phiên bản `1797527974-023f`, khổ 1440px (2 trang điện thoại khổ 390×844).

## Cách dùng khi code giao diện
- **Bố cục, thứ tự khối, nhãn nút, chữ trên màn hình** làm theo ảnh trong `anh/`.
- **Màu, cỡ chữ, khoảng cách chính xác** lấy trong file nguồn `nguon/*.dc.html` (HTML tĩnh, mở bằng trình soạn thảo để đọc giá trị CSS).
- **Số liệu trong ảnh chỉ là minh họa cũ, không phải đáp án.** Ví dụ trang chủ còn ghi 8 hóa đơn, tổng 23.751.500đ, có hóa đơn cho P4.
  - Số đúng để kiểm thử là bảng SRS mục 7: 7 hóa đơn, tổng 22.231.000đ; P4 người nhà, P10 trống.
- **Quy tắc tính tiền** theo BA/SRS mới nhất. Ảnh khác tài liệu thì **tài liệu thắng**, rồi ghi chỗ lệch vào "Vấn đề còn mở" trong `plans/plan.md`.
  - Ví dụ: phí cố định thu sau theo `docs/phi-thu-sau`.
- Chữ ≥ 15px trên máy tính, ≥ 16px trên điện thoại. Không emoji. Màu trạng thái theo SRS mục 8.
- Tiêu chí xong một màn: chụp màn đã làm ở khổ 1440, đặt cạnh ảnh thiết kế, rồi ghi các chỗ khác nhau vào PR.

## Mục lục

| # | Trang (bấm để xem ảnh) | Đường dẫn trong app | Yêu cầu |
|---|---|---|---|
| 1 | [Trang chủ – Việc của kỳ](anh/01-Main.png) | `/chu-nha/cho-thue (trang "Hôm nay làm gì?")` | ROOM-14 |
| 2 | [Phòng và người thuê: tìm theo phòng, số điện thoại, tên; nút Trả phòng](anh/02-Phong.png) | `/chu-nha/phong` | ROOM-01, ROOM-02, TEN-04 |
| 3 | [Trả phòng 5 bước: người làm thủ tục, báo trước, kiểm đồ, số cuối, tất toán](anh/03-TraPhong.png) | `/chu-nha/tra-phong` | ROOM-09, BR-20, BR-24..26, BR-31, BR-36 |
| 4 | [Nhận người vào ở: thời hạn, giá và cọc, ảnh đồng hồ, kiểm đồ, bản cam kết](anh/04-NhanVaoO.png) | `chưa có (mở từ trang Phòng)` | ROOM-02, BR-31, BR-35 |
| 5 | [Chỉ số điện nước: chủ nhà nhập hoặc duyệt số đọc từ ảnh](anh/05-ChiSo.png) | `/chu-nha/chi-so` | ROOM-03, BR-01, BR-27, BR-37 (ảnh: MVP-2) |
| 6 | [Người thuê chụp số đồng hồ (điện thoại)](anh/06-ChupSo.png) | `chưa có (MVP-2)` | BR-37 |
| 7 | [Hóa đơn: mỗi phòng một hóa đơn tổng, xem trước, gửi](anh/07-HoaDon.png) | `/chu-nha/hoa-don` | ROOM-04, ROOM-15, BR-03, BR-04 |
| 8 | [Thu tiền: tiền mặt, ghép chuyển khoản](anh/08-ThuTien.png) | `/chu-nha/thanh-toan` | ROOM-06, ROOM-07, BR-38 |
| 9 | [Thông báo (chuông) và 23 loại thông báo](anh/09-ThongBao.png) | `/chu-nha/thong-bao` | NOTI-01..03, BR-39 |
| 10 | [Sổ thu chi, lịch lọc theo tháng](anh/10-SoThuChi.png) | `/chu-nha/chi-tieu` | EXP-07..10, BR-28, BR-29 |
| 11 | [Cài đặt nhà (9 mục, có đổi mật khẩu và giao diện sáng/tối)](anh/11-CaiDat.png) | `/chu-nha/thiet-lap/chinh-sua` | SET-11..14 |
| 12 | [Trang mở đầu và bảng giá](anh/12-BangGia.png) | `/ (trang mở đầu)` | SUB-06, BA mục 6 |
| 13 | [Đăng ký hai nhánh](anh/13-DangKy.png) | `/dang-ky` | AUTH-06 |
| 14 | [Quên mật khẩu: xác thực qua email hoặc số điện thoại đã đăng ký](anh/14-QuenMatKhau.png) | `chưa có` | AUTH-08..10, BR-41 |
| 15 | [Giá đền đồ đạc: khóa 365 ngày, chỉ chủ hộ sửa](anh/15-GiaDen.png) | `chưa có` | ROOM-16..18, BR-32..34 |
| 16 | [Người thuê nhận đề nghị đổi giá đền (điện thoại)](anh/16-DeNghiGia.png) | `chưa có` | ROOM-18, BR-34 |
| 17 | [Quản trị – Tổng quan (tài khoản riêng)](anh/17-QuanTri.png) | `/quan-tri` | ADM-01, ADM-02, ADM-11 |
| 17b | [Quản trị – Danh sách hộ, chi tiết hộ và lịch sử trả tiền gói](anh/17b-QuanTri-ho.png) | `/quan-tri` mục Danh sách hộ | ADM-03, ADM-11 |
| 17c | [Quản trị – Kích hoạt, gia hạn tay và các lần làm tay gần đây](anh/17c-QuanTri-kich.png) | `/quan-tri` mục Kích hoạt | ADM-04 |
| 17d | [Quản trị – Đối soát tiền gói: số tổng, bộ lọc, khớp tay, thiếu tiền](anh/17d-QuanTri-doi.png) | `/quan-tri` mục Đối soát | ADM-05 |
| 17e | [Quản trị – Hỗ trợ tài khoản: mật khẩu tạm, khóa/mở khóa, lịch sử](anh/17e-QuanTri-tk.png) | `/quan-tri` mục Hỗ trợ | ADM-07 |
| 17f | [Quản trị – Bảng giá gói](anh/17f-QuanTri-gia.png) | `/quan-tri` mục Bảng giá | ADM-08 |
| 17g | [Quản trị – Nhật ký quản trị có bộ lọc](anh/17g-QuanTri-log.png) | `/quan-tri` mục Nhật ký | ADM-06 |

Trang "Nhận người vào ở" và "Trả phòng" mở từ nút trên trang Phòng. Đường dẫn "chưa có" là trang chưa dựng; tên đường dẫn quyết khi lập kế hoạch tính năng đó.

## Cập nhật ảnh
Sửa canvas trước, rồi chụp lại cả bộ và thay file trong `anh/` và `nguon/` trong cùng một commit. Ghi phiên bản canvas mới ở đầu file này.
