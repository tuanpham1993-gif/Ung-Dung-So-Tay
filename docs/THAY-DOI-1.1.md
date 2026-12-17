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
| L02 | Kỳ theo tháng lịch hay ngày chốt | BR-11, BR-27: tiền phòng theo tháng lịch, ngày chốt chỉ cho điện nước (chốt lại 17/12/2026, xem mục 3) |
| L03 | Trả phòng giữa kỳ đã trả trước | BR-26 |
| L04 | Quy tắc hoàn cọc khác code | BR-06, BR-20, BR-24 (3 mức phạt), BR-22 |
| L05 | Số hoàn âm | BR-25 |
| L06 | Cách đếm 6 tháng, 30 ngày | BR-20 |
| L07 | Tiền phòng vào sổ chi tiêu | Bỏ BR-12 và FR-EXP-02; báo cáo tiền phòng riêng (FR-REP-03); cọc là tiền giữ hộ (BR-06) |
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
| T01 | Kết nối nhận tiền từng hộ | SRS mục 2; FR-ROOM-07 (MVP-2) |
| T02 | Khớp chuyển khoản | BR-05, BR-38 |
| T03 | Tên đăng nhập người thuê trùng giữa các hộ | FR-AUTH-03: đăng nhập bằng số điện thoại |
| T04 | Cách làm tròn, chia đồng hồ chung | BR-13, BR-18 |
| T05 | Kỳ hóa đơn điện lực lệch ngày chốt | BR-14: thêm ngày đầu, ngày cuối; BA 5.4 khuyến nghị |
| T06 | Nhắc nợ chỉ trong app | BR-39, mục 3.9: Zalo (MVP-1 thao tác tay, MVP-2 tự động) |
| T07 | Ngày sinh, giới tính | Bỏ (NFR-05, SRS mục 5) |
| T08 | Lập hóa đơn trùng | FR-ROOM-04: ràng buộc duy nhất |
| T09 | Quản trị dùng chung tài khoản người nhà | BR-23, FR-AUTH-09: tách tài khoản |
| T10 | Sao lưu | NFR-06 |
| T11 | Mức trần giá điện | BR-09; câu hỏi mở |

### Thiết kế

| Mã | Vấn đề | Đã xử lý ở |
| --- | --- | --- |
| D01 | MVP quá rộng | Chia MVP-1, MVP-2 (SRS mục 7) |
| D02 | Chưa có màn chu kỳ tháng | FR-ROOM-14 "Việc của kỳ" |
| D03 | Hóa đơn chỉ trong app | BR-30, FR-ROOM-05 |
| D04 | "3 thao tác" chưa rõ việc chính | NFR-03: 5 việc chính và số thao tác |
| D05 | Sổ chi tiêu người thuê | FR-TEN-09 hạ xuống Để sau |
| D06 | Menu dẫn tới trang 404 | NFR-11 |
| D07 | Không có thiết kế giao diện | SRS mục 8, canvas 16 trang |
| D08 | Người nhà xem sổ chi tiêu | BR-29: mỗi người một sổ riêng |

## 2. Quyết định mới khi duyệt khung giao diện (hạng mục 3)

| # | Quyết định | Quy tắc, yêu cầu |
| --- | --- | --- |
| 1 | Báo trả phòng có 2 lựa chọn: có báo (ngày báo) / không báo | BR-36 |
| 2 | Thời hạn ở là tùy chọn: chưa xác định / có thời hạn | BR-35 |
| 3 | Tìm phòng theo số phòng, số điện thoại, tên | FR-ROOM-01 |
| 4 | Trả phòng mở từ nút trên dòng phòng; ghi rõ ai làm thủ tục | FR-ROOM-09 |
| 5 | Kiểm đồ đạc có ảnh lúc nhận và lúc trả; bản cam kết hai bên ký | BR-31, FR-ROOM-02, FR-TEN-05 |
| 6 | Trang Giá đền đồ đạc: chủ hộ đặt giá, hao mòn, phí sửa | BR-32, FR-ROOM-16 |
| 7 | Chỉ chủ hộ sửa giá đền; người nhà và người thuê chỉ xem; quản trị không đặt giá | BR-33 |
| 8 | Giá đã ký là giá đã khóa; mặc định giá mới chỉ áp người thuê mới; muốn áp người đang ở thì người thuê phải đồng ý; 7 ngày im lặng thì giữ giá cũ; nhật ký không xóa được | BR-34, FR-ROOM-18, FR-TEN-06 |
| 9 | Mỗi năm chỉ đổi giá đền 1 lần, khóa 365 ngày, thông báo đỏ đếm ngược | BR-32, FR-ROOM-17 |
| 10 | Trong lúc khóa được thêm món mới; không có chức năng giảm giá riêng | BR-32 |
| 11 | Đọc chỉ số từ ảnh: chủ nhà chụp mốc lúc nhận phòng, người thuê chụp hằng tháng, app tự cập nhật khi chắc chắn | BR-37 (MVP-2) |
| 12 | Trang Thu tiền, ghép tiền chuyển khoản | BR-38, FR-ROOM-06, FR-ROOM-07 |
| 13 | Chuông thông báo và 23 loại thông báo | BR-39, SRS 3.9 |
| 14 | Lịch Sổ thu chi lọc theo tháng | FR-EXP-03 |
| 15 | Đổi mật khẩu; giao diện Sáng / Tối / Theo máy | FR-AUTH-06, FR-SET-13 |
| 16 | Quên mật khẩu qua số điện thoại hoặc email đã đăng ký; thêm ô email không bắt buộc khi đăng ký | BR-41, FR-AUTH-07 |

## 3. Sửa sau rà soát bản 1.1 (17/12/2026)

| # | Vấn đề rà soát phát hiện | Quyết định, cách sửa |
| --- | --- | --- |
| 1 | BR-20 (trừ nợ vào cọc) và nghiệm thu P9 (trả thêm 425.000đ) mâu thuẫn | Chủ dự án chọn **Cách B**: ở chưa đủ thời gian tối thiểu thì mất toàn bộ cọc; nợ, đền, phí vệ sinh trả riêng. Viết lại BR-20, BR-06; P9 giữ 425.000đ |
| 2 | Mã FR bị đánh số lại, lệch với code, `plans/`, skill | Trả lại đúng số của bản 1.0 cho mọi nhóm AUTH, SET, ROOM, EXP, TEN, SUB, REP, ADM; yêu cầu mới đánh số tiếp từ cuối; mã bỏ giữ dòng ghi "Bỏ" |
| 3 | Chưa có kỳ trước lần chốt đầu | Chủ dự án chốt: **tiền phòng theo tháng lịch** (ngày 1 đến cuối tháng); ngày chốt do chủ hộ quy định, chỉ dùng cho điện nước. Hóa đơn vào ở chỉ thu cọc. Viết lại BA 5.6, BR-11, BR-15, BR-27 và ví dụ nghiệm thu |
| 4 | SRS 3.8 và mục 5 ghi "giữ như 1.0" nhưng thiếu nội dung | Chép lại đầy đủ bảng ADM và bảng thực thể |
| 5 | Người nhà nhận người, trả phòng nhưng không có quyền đó | Thêm quyền "nhận người và trả phòng" (FR-AUTH-03, SRS mục 4, 5) |
| 6 | Tổng 23.751.500đ không kiểm được | Thêm bảng số liệu kiểm thử 7 hóa đơn, tổng 22.231.000đ (SRS mục 7). Số trên canvas chỉ minh họa |
| 7 | `AGENTS.md` còn BR-01..BR-23 và chữ ≥ 16px | Sửa thành BR-01..BR-41; chữ thân ≥ 15px trên máy tính, ≥ 16px trên điện thoại (khớp NFR-03) |

Quyết định bổ sung sau lần rà thứ hai (17/12/2026), thay câu "Hóa đơn vào ở chỉ thu cọc" ở dòng 3 bảng trên:

- Tiền phòng **thu trước**; lúc vào ở thu cọc cùng tiền phòng tháng vào ở (vào giữa tháng tính theo ngày).
- Phí cố định (rác, wifi, giữ xe) **thu sau** cùng điện nước, theo sổ thu thật của nhà mẫu (chủ dự án chốt lại 17/12/2026).
- Điện nước thu sau, tính lần đầu ở lần chốt của tháng sau tháng vào ở.
- Hạn đóng là số ngày sau khi gửi hóa đơn (nhà mẫu: 3 ngày).
- Ở chưa đủ thời gian tối thiểu: mất cọc; hoàn tiền phòng những ngày chưa ở hay không do chủ nhà quyết.

Sửa sau lần rà thứ ba (17/12/2026):

| # | Vấn đề | Cách sửa |
| --- | --- | --- |
| 1 | Phòng thiếu chỉ số (P8) thì chưa thu được tiền phòng | Chủ dự án chốt: **mỗi tháng một hóa đơn tổng**. Tiền phòng ghi sẵn vào hóa đơn nháp, ngày chốt thêm điện nước rồi gửi một lần. Phòng thiếu số: chờ số, hoặc "Gửi trước tiền phòng" và điện nước cộng vào hóa đơn tháng sau. Không có hóa đơn thứ hai (BA 4.1, 5.6, BR-11; FR-ROOM-04) |
| 2 | Nghiệm thu trả phòng không nói còn tiền trả trước hay không | Thêm giả định chung: trả phòng ngày cuối tháng, tiền phòng tháng đó đã thu đủ |
| 3 | Danh sách sửa code thiếu kiểu thu, hạn đóng | Bổ sung mục 4: bỏ lựa chọn kiểu thu, hạn đóng theo số ngày, hóa đơn vào ở, hóa đơn tổng, loại hóa đơn |
| 4 | Chữ "kỳ" không còn định nghĩa | Định nghĩa "kỳ chốt số", "nợ kỳ cuối", 4 loại hóa đơn (SRS mục 1, BA 5.6, BR-14) |
| 5 | BA mục 2 ghi 9 phòng đang thuê | Sửa thành 8 (P1–P3, P5–P9); P4 là phòng người nhà, P10 trống |

## 4. Việc tiếp theo

Hạng mục 4 là sửa code cho khớp bản 1.1:

- **Migration:** bỏ `birth_date`, `gender`.
- **Tháng tính tiền:** code hiện tính kỳ từ ngày chốt đến trước ngày chốt sau. Cần đổi sang tiền phòng theo tháng lịch, điện nước theo lần chốt (BR-11, BR-27).
- **Số ngày ở:** code hiện tính cả ngày trả phòng. Cần sửa theo BR-15: tính ngày vào, không tính ngày trả.
- **Kiểu thu:** code đang có lựa chọn "kiểu thu" (trả trước / trả sau). Bản 1.1 cố định tiền phòng thu trước, phí cố định và điện nước thu sau, nên bỏ lựa chọn này (gỡ cột trong migration, gỡ ô trong cài đặt).
- **Hạn đóng:** code đang lưu hạn đóng theo ngày trong tháng. Đổi sang `due_days`, số ngày sau khi gửi hóa đơn (nhà mẫu 3 ngày).
- **Hóa đơn vào ở:** gồm cọc và tiền phòng của tháng vào ở, tính theo ngày nếu vào giữa tháng.
- **Lần chốt trong tháng vào ở:** không lập điện nước; số dùng cộng vào lần chốt tháng sau.
- **Hóa đơn tổng hằng tháng:** hóa đơn nháp tạo sẵn với tiền phòng tháng này và phí cố định tháng trước; nhập chỉ số thì thêm dòng điện nước vào cùng hóa đơn. Thêm nút "Gửi trước tiền phòng" cho phòng thiếu số; lần chốt sau tính một dòng điện nước gộp hai kỳ theo đơn giá của kỳ sau; trả phòng trước đó thì tính vào hóa đơn cuối.
- **Loại hóa đơn (4 loại):** vào ở, tháng, cuối, điều chỉnh (code đã có loại điều chỉnh cho BR-03, giữ nguyên). Ràng buộc chống lập trùng tính theo lượt thuê + tháng + loại (một phòng có thể đổi người trong tháng).
- **Làm tròn:** 3 cách, nửa lên (BR-18).
- **Tất toán:** 3 mức phạt; ở chưa đủ thời gian tối thiểu thì mất cọc và trả riêng nợ (BR-20); số hoàn âm thành khoản nợ.
- **Tài khoản:** người thuê đăng nhập bằng số điện thoại.
- **Sổ thu chi:** gắn với người.
- **Hóa đơn:** mã chuyển khoản, đường dẫn xem hóa đơn.
- **Giao diện:** ẩn menu chưa làm.
- **Test:** cập nhật test nghiệm thu theo SRS mục 7, gồm bảng số liệu kiểm thử 7 hóa đơn.
- **Canvas và dữ liệu mẫu:** đổi số liệu minh họa sang bảng kiểm thử; bỏ hóa đơn của P4 (phòng người nhà).

Mỗi tính năng làm theo quy trình kiểm thử 7 bước.

**Chỗ còn nhắc quy tắc đã bỏ BR-12** (tiền phòng tự vào sổ chi tiêu). Cần sửa khi làm đến:

- `docs/PHAN-CONG.md` (dòng F04);
- `plans/features/F04-so-chi-tieu.md`;
- `.claude/skills/sotay-database-schema/SKILL.md` và `.claude/skills/sotay-room-billing/SKILL.md`. Hai file này chủ dự án tự sửa, vì Claude không được ghi vào `.claude`.
