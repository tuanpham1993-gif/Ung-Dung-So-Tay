# Thay đổi BA/SRS bản 1.1

17/12/2026 · @TuanPham

Bản 1.1 ghi lại hai đợt quyết định của chủ dự án:

- **Hạng mục 1:** rà soát 34 vấn đề của BA/SRS 1.0, 10 câu hỏi, bảng giá và 6 quy tắc gói. Chi tiết nằm trong tài liệu "Rà soát BA và SRS" (Claude Doc).
- **Hạng mục 3:** duyệt khung giao diện máy tính 16 trang. Bản thiết kế: [canvas](https://claude.ai/artifact/JTdrepmcEWeLxebbrpAqxg).

## 1. Xử lý 34 vấn đề

### Logic nghiệp vụ

| Mã | Vấn đề | Đã xử lý ở |
| --- | --- | --- |
| L01 | Làm tròn từng dòng mâu thuẫn BR-18 | BR-18: ba cách làm tròn, nửa lên |
| L02 | Kỳ theo tháng lịch hay ngày chốt | BR-11, BR-27; ví dụ nghiệm thu viết lại theo ngày chốt |
| L03 | Trả phòng giữa kỳ đã trả trước | BR-26 |
| L04 | Quy tắc hoàn cọc khác code | BR-06, BR-20, BR-24 (3 mức phạt), BR-22 |
| L05 | Số hoàn âm | BR-25 |
| L06 | Cách đếm 6 tháng, 30 ngày | BR-20 |
| L07 | Tiền phòng vào sổ chi tiêu | Bỏ BR-12; báo cáo tiền phòng riêng (FR-REP-02); cọc là tiền giữ hộ (BR-06) |
| L08 | Chia chênh lệch điện vượt trần | BR-21 kiểm trần |
| L09 | Người thuê gói miễn phí nhận hóa đơn thế nào | BR-30: đường dẫn + VietQR qua Zalo cho mọi gói |
| L10 | Hạ gói | BA 6.3: hết thử thì chỉ xem và xuất Excel |
| L11 | Bảng gói | BA 6.1–6.3: hai gói, bảng giá mới; bỏ "tin phòng trống" |
| L12 | Trả phòng là Nên có | FR-ROOM-09 nâng lên MVP-1 |
| L13 | Trạng thái Hủy, Quá hạn, trả thừa | BR-04 |
| L14 | Cọc hai nguồn | BA 5.3: cọc chỉ lưu ở lượt thuê |
| L15 | Lệch nhỏ giữa tài liệu và code | Sửa trong toàn bộ bản 1.1 (thứ tự BR, phòng không bắt buộc thuộc lầu, thiết lập không hỏi ngày chốt) |

### Kỹ thuật

| Mã | Vấn đề | Đã xử lý ở |
| --- | --- | --- |
| T01 | Kết nối nhận tiền từng hộ | SRS mục 2; FR-ROOM-12 (MVP-2) |
| T02 | Khớp chuyển khoản | BR-05, BR-38 |
| T03 | Tên đăng nhập người thuê trùng giữa các hộ | FR-AUTH-03: đăng nhập bằng số điện thoại |
| T04 | Cách làm tròn, chia đồng hồ chung | BR-13, BR-18 |
| T05 | Kỳ hóa đơn điện lực lệch ngày chốt | BR-14: thêm ngày đầu, ngày cuối; BA 5.4 khuyến nghị |
| T06 | Nhắc nợ chỉ trong app | BR-39, mục 3.9: Zalo (MVP-1 thao tác tay, MVP-2 tự động) |
| T07 | Ngày sinh, giới tính | Bỏ (NFR-05, SRS mục 5) |
| T08 | Lập hóa đơn trùng | FR-ROOM-05: ràng buộc duy nhất |
| T09 | Quản trị dùng chung tài khoản người nhà | BR-23, FR-AUTH-09: tách tài khoản |
| T10 | Sao lưu | NFR-06 |
| T11 | Mức trần giá điện | BR-09; câu hỏi mở |

### Thiết kế

| Mã | Vấn đề | Đã xử lý ở |
| --- | --- | --- |
| D01 | MVP quá rộng | Chia MVP-1, MVP-2 (SRS mục 7) |
| D02 | Chưa có màn chu kỳ tháng | FR-ROOM-01 "Việc của kỳ" |
| D03 | Hóa đơn chỉ trong app | BR-30, FR-ROOM-06 |
| D04 | "3 thao tác" chưa rõ việc chính | NFR-03: 5 việc chính và số thao tác |
| D05 | Sổ chi tiêu người thuê | FR-TEN-07 hạ xuống Để sau |
| D06 | Menu dẫn tới trang 404 | NFR-11 |
| D07 | Không có thiết kế giao diện | SRS mục 8, canvas 16 trang |
| D08 | Người nhà xem sổ chi tiêu | BR-29: mỗi người một sổ riêng |

## 2. Quyết định mới khi duyệt khung giao diện (hạng mục 3)

| # | Quyết định | Quy tắc, yêu cầu |
| --- | --- | --- |
| 1 | Báo trả phòng có 2 lựa chọn: có báo (ngày báo) / không báo | BR-36 |
| 2 | Thời hạn ở là tùy chọn: chưa xác định / có thời hạn | BR-35 |
| 3 | Tìm phòng theo số phòng, số điện thoại, tên | FR-ROOM-02 |
| 4 | Trả phòng mở từ nút trên dòng phòng; ghi rõ ai làm thủ tục | FR-ROOM-09 |
| 5 | Kiểm đồ đạc có ảnh lúc nhận và lúc trả; bản cam kết hai bên ký | BR-31, FR-ROOM-03, FR-TEN-03 |
| 6 | Trang Giá đền đồ đạc: chủ hộ đặt giá, hao mòn, phí sửa | BR-32, FR-ROOM-14 |
| 7 | Chỉ chủ hộ sửa giá đền; người nhà và người thuê chỉ xem; quản trị không đặt giá | BR-33 |
| 8 | Giá đã ký là giá đã khóa; mặc định giá mới chỉ áp người thuê mới; muốn áp người đang ở thì người thuê phải đồng ý; 7 ngày im lặng thì giữ giá cũ; nhật ký không xóa được | BR-34, FR-ROOM-16, FR-TEN-04 |
| 9 | Mỗi năm chỉ đổi giá đền 1 lần, khóa 365 ngày, thông báo đỏ đếm ngược | BR-32, FR-ROOM-15 |
| 10 | Trong lúc khóa được thêm món mới; không có chức năng giảm giá riêng | BR-32 |
| 11 | Đọc chỉ số từ ảnh: chủ nhà chụp mốc lúc nhận phòng, người thuê chụp hằng tháng, app tự cập nhật khi chắc chắn | BR-37 (MVP-2) |
| 12 | Trang Thu tiền, ghép tiền chuyển khoản | BR-38, FR-ROOM-08, FR-ROOM-12 |
| 13 | Chuông thông báo và 23 loại thông báo | BR-39, SRS 3.9 |
| 14 | Lịch Sổ thu chi lọc theo tháng | FR-EXP-03 |
| 15 | Đổi mật khẩu; giao diện Sáng / Tối / Theo máy | FR-AUTH-06, FR-SET-12 |
| 16 | Quên mật khẩu qua số điện thoại hoặc email đã đăng ký; thêm ô email không bắt buộc khi đăng ký | BR-41, FR-AUTH-07 |

## 3. Việc tiếp theo

Hạng mục 4 là sửa code cho khớp bản 1.1:

- **Migration:** bỏ `birth_date`, `gender`.
- **Kỳ và làm tròn:** kỳ theo ngày chốt ghi ở lần chốt đầu; làm tròn 3 cách.
- **Tất toán:** 3 mức phạt; số hoàn âm thành khoản nợ.
- **Tài khoản:** người thuê đăng nhập bằng số điện thoại.
- **Sổ thu chi:** gắn với người.
- **Hóa đơn:** mã chuyển khoản, đường dẫn xem hóa đơn.
- **Giao diện:** ẩn menu chưa làm.
- **Test:** cập nhật test nghiệm thu theo SRS mục 7.

Mỗi tính năng làm theo quy trình kiểm thử 7 bước.

**Chỗ còn nhắc quy tắc đã bỏ BR-12** (tiền phòng tự vào sổ chi tiêu). Cần sửa khi làm đến:

- `docs/PHAN-CONG.md` (dòng F04);
- `plans/features/F04-so-chi-tieu.md`;
- `.claude/skills/sotay-database-schema/SKILL.md` và `.claude/skills/sotay-room-billing/SKILL.md`. Hai file này chủ dự án tự sửa, vì Claude không được ghi vào `.claude`.
