# SRS – Ứng dụng Sổ tay tài chính gia đình

Bản 1.1 · 17/12/2026 · @TuanPham

Đặc tả yêu cầu phần mềm. Quy tắc nghiệp vụ (mã BR-xx), quy trình và mô hình kinh doanh nằm trong [BA.md](BA.md). Danh sách thay đổi nằm trong [THAY-DOI-1.1.md](THAY-DOI-1.1.md).

**Bản 1.1 (17/12/2026)** thay đổi so với bản 1.0:
- Chia MVP-1 và MVP-2.
- Thêm các phân hệ: Việc của kỳ, gửi hóa đơn qua Zalo, thu tiền và ghép tiền, trả phòng 5 bước, giá đền đồ đạc, sổ thu chi riêng từng người, thông báo, quên mật khẩu, giao diện sáng/tối.
- Thêm phụ lục thiết kế giao diện (mục 8).

## 1. Giới thiệu

Tài liệu mô tả yêu cầu để thiết kế, lập trình và kiểm thử. Phạm vi gồm hai phân hệ, **Sổ tiền phòng** và **Sổ thu chi**, cùng tài khoản, phân quyền, thông báo, gói và thanh toán gói.

**Thuật ngữ**

| Thuật ngữ | Nghĩa |
| --- | --- |
| Hộ (household) | Một gia đình dùng Gói 1, có nhà, phòng, bảng giá riêng |
| Chủ hộ | Người tạo hộ và trả phí Gói 1; có toàn quyền trong hộ |
| Người nhà | Tài khoản được chủ hộ mời, dùng chung gói, có quyền theo cấp |
| Phòng | Đơn vị cho thuê hoặc phòng người nhà |
| Lượt thuê (tenancy) | Một người hoặc nhóm thuê ở một phòng, từ ngày vào đến ngày ra |
| Kỳ | Từ ngày chốt đến trước ngày chốt tháng sau (BR-11) |
| Ngày chốt | Ngày ghi chỉ số hằng tháng, ghi ở lần chốt số đầu tiên (BR-27) |
| Đồng hồ (meter) | Đồng hồ điện hoặc nước; riêng một phòng hoặc chung nhiều phòng; có seri |
| Hóa đơn | Tổng tiền một phòng phải trả trong một kỳ, gồm nhiều dòng phí |
| Mã chuyển khoản | Mã ngắn, duy nhất của mỗi hóa đơn, nằm sẵn trong nội dung VietQR |
| Bản cam kết bàn giao | Danh sách đồ đạc kèm ảnh và giá đền, hai bên ký lúc nhận phòng |
| Giá đền | Phí sửa khi hư và tiền đền khi mất của từng món đồ |
| Sổ thu chi | Sổ ghi thu và chi riêng của mỗi tài khoản |
| Gói 1 / Gói 2 | Nhà trọ + Sổ thu chi / Chỉ Sổ thu chi |
| OCR | Đọc chữ, số trong ảnh |
| BR-xx | Mã quy tắc nghiệp vụ, định nghĩa trong BA |

## 2. Tổng quan hệ thống

Hệ thống là một Web App dùng chung cho mọi hộ và mọi vai trò. Giao diện đổi theo vai trò; quyền truy cập do máy chủ quyết định.

| Thành phần | Công nghệ |
| --- | --- |
| Giao diện | Next.js 16, React 19, Tailwind 4; PWA |
| Máy chủ | Python FastAPI, Pydantic, SQLAlchemy 2, Alembic; Router → Service → Repository → Model |
| Cơ sở dữ liệu | PostgreSQL 16 |
| Thanh toán | VietQR; dịch vụ báo biến động số dư (SePay hoặc Casso) cho từng hộ (MVP-2) |
| Gửi tin | Chia sẻ đường dẫn qua Zalo (MVP-1); SMS, email, Web Push (MVP-2) |
| Đọc ảnh | Dịch vụ OCR (MVP-2) |
| Triển khai | Docker |

**Kết nối nhận tiền của từng hộ (MVP-2):**
- Mỗi hộ có đường dẫn nhận thông báo và khóa bí mật riêng, lưu mã hóa.
- Màn "Kết nối nhận tiền" hướng dẫn từng bước.
- App xác thực chữ ký mỗi thông báo tiền về và chống trùng theo mã giao dịch ngân hàng.

## 3. Yêu cầu chức năng

Mức ưu tiên:
- **MVP-1:** nhà mình dùng thật.
- **MVP-2:** mở cho xóm.
- **Để sau:** chưa làm trong bản 1.

Mã có (1.1) là mới hoặc viết lại.

### 3.1 Tài khoản và xác thực (AUTH)

| Mã | Yêu cầu | Ưu tiên |
| --- | --- | --- |
| FR-AUTH-01 (1.1) | Trang giới thiệu và bảng giá trước khi đăng nhập. Đăng ký hai nhánh: "Tôi có nhà cho thuê" (Gói 1) và "Chỉ ghi thu chi" (Gói 2). Đăng ký bằng họ tên, số điện thoại, email (không bắt buộc), mật khẩu | MVP-1 (bảng giá MVP-2) |
| FR-AUTH-02 | Đăng nhập, đăng xuất, nhớ đăng nhập trên thiết bị | MVP-1 |
| FR-AUTH-03 (1.1) | Chủ hộ mời người nhà và cấp quyền: xem, thu tiền, nhập chỉ số, lập hóa đơn. Người thuê có tài khoản đăng nhập bằng **số điện thoại**, app tạo khi nhận người | MVP-1 |
| FR-AUTH-04 | Bắt đổi mật khẩu ở lần đăng nhập đầu; chủ hộ đặt lại mật khẩu cho người nhà và người thuê | MVP-1 |
| FR-AUTH-05 | Khi trả phòng, tài khoản người thuê chuyển sang chỉ xem lịch sử | MVP-1 |
| FR-AUTH-06 (1.1) | Đổi mật khẩu trong Cài đặt → Tài khoản: mật khẩu hiện tại, mật khẩu mới, nhập lại; ít nhất 8 ký tự, có chữ và số, khác mật khẩu cũ. Đổi xong thì đăng xuất mọi máy khác | MVP-1 |
| FR-AUTH-07 (1.1) | Quên mật khẩu qua SMS hoặc email: 3 bước nhận mã → nhập mã → mật khẩu mới (BR-41) | MVP-2 |
| FR-AUTH-08 (1.1) | Đổi số điện thoại hoặc email đăng ký, có xác thực mã (BR-41) | MVP-2 |
| FR-AUTH-09 (1.1) | Tài khoản quản trị hệ thống tách riêng khỏi tài khoản người nhà (BR-23) | MVP-2 |

### 3.2 Thiết lập nhà và cài đặt (SET)

| Mã | Yêu cầu | Ưu tiên |
| --- | --- | --- |
| FR-SET-01 (1.1) | Thiết lập nhà: cấu trúc (dãy, lầu, phòng; app tự sinh phòng), bảng phí và loại xe, đồng hồ (có seri), cài đặt trả phòng và cọc. Không hỏi ngày chốt (BR-27). Xem trước một hóa đơn mẫu | MVP-1 |
| FR-SET-02 | Cấu trúc nhà linh hoạt; thêm, bớt, đổi tên phòng không ảnh hưởng hóa đơn đã lập (BR-19) | MVP-1 |
| FR-SET-03 | Khoản phí với cách tính: theo chỉ số, chia theo hóa đơn điện lực, theo người, theo phòng, theo xe, khoán, khi trả phòng. Mỗi khoản có cờ tính theo ngày | MVP-1 |
| FR-SET-04 | Giá 3 cấp (BR-02); áp dụng hàng loạt | MVP-1 |
| FR-SET-05 | Đồng hồ riêng, chung, không có đồng hồ (BR-13) | MVP-1 |
| FR-SET-06 | Loại xe và giá giữ xe (BR-16) | MVP-1 |
| FR-SET-07 (1.1) | Cài đặt "Hóa đơn và thu tiền": hạn đóng, làm tròn 3 cách (BR-18), tài khoản nhận tiền VietQR, chia chênh lệch điện (BR-21) | MVP-1 |
| FR-SET-08 (1.1) | Đổi giá phí áp dụng từ kỳ sau; ghi ai đổi, lúc nào; báo chủ hộ và người nhà (BR-17) | MVP-1 |
| FR-SET-09 | Loại phòng: cho thuê, người nhà, trống, ngưng sử dụng | MVP-1 |
| FR-SET-10 (1.1) | Cài đặt "Trả phòng và cọc": số ngày phải báo trước, thời gian ở tối thiểu, mức phạt 100/50/20%, cách hoàn tiền phòng trả trước (BR-20, BR-24, BR-26) | MVP-1 |
| FR-SET-11 (1.1) | Trang Cài đặt nhà gồm 9 mục: Thông tin nhà, Giá điện nước và phí, Hóa đơn và thu tiền, Trả phòng và cọc, Người nhà dùng chung, Gói đang dùng, Tài khoản và mật khẩu, Giao diện, Hiệu ứng | MVP-1 |
| FR-SET-12 (1.1) | Giao diện Sáng / Tối / Theo máy, chọn riêng cho từng tài khoản. Màu trạng thái hóa đơn giữ nguyên ý nghĩa ở cả hai chế độ | MVP-1 (chế độ Tối áp dụng sau khi duyệt bảng màu tối) |
| FR-SET-13 (1.1) | Hiệu ứng bật/tắt: ngày thường bong bóng; Noel 20–26/12 bông tuyết; Tết Dương 31/12–2/1 pháo hoa; Tết Nguyên Đán pháo hoa và con giáp. Máy bật giảm chuyển động thì tự tắt | MVP-1 |
| FR-SET-14 | Nhập danh sách phòng từ Excel | Để sau |

### 3.3 Sổ tiền phòng (ROOM)

| Mã | Yêu cầu | Ưu tiên |
| --- | --- | --- |
| FR-ROOM-01 (1.1) | Trang chủ chủ hộ "Việc của kỳ": 4 ô số liệu (phải thu, đã thu, còn phải thu, phòng trống); danh sách 5 bước của kỳ (chốt số → hóa đơn điện lực → lập hóa đơn → gửi → theo dõi thu), bước nào xong thì tự đánh dấu; mục "Cần để ý"; bảng phòng chưa đóng tiền | MVP-1 |
| FR-ROOM-02 (1.1) | Trang Phòng và người thuê: bảng mọi phòng; lọc theo tình trạng; **tìm theo số phòng, số điện thoại (từ 3 số) hoặc tên, có dấu hay không dấu**; khung chi tiết phòng bên phải; cột Thao tác có nút "Trả phòng" (phòng có người) hoặc "Nhận người" (phòng trống) | MVP-1 |
| FR-ROOM-03 (1.1) | Nhận người vào ở 5 phần: người thuê; ngày vào và thời hạn ở tùy chọn (BR-35); giá phòng và cọc; chụp đồng hồ lúc nhận phòng; kiểm đồ đạc và bản cam kết (BR-31) | MVP-1 |
| FR-ROOM-04 (1.1) | Nhập chỉ số cả bảng cho mọi phòng (điện cũ → mới, nước cũ → mới, số dùng); kiểm theo BR-01; ô thiếu số tô đỏ; ngày dạng dd/mm/yyyy | MVP-1 |
| FR-ROOM-05 (1.1) | Lập hóa đơn cho phòng đã đủ số, tính theo ngày (BR-15), xem trước rồi gửi. Không nhân đôi khi bấm lập hai lần (ràng buộc duy nhất phòng + kỳ + loại) | MVP-1 |
| FR-ROOM-06 (1.1) | Hóa đơn có mã VietQR, mã chuyển khoản duy nhất (BR-05), đường dẫn xem không cần đăng nhập và nút "Gửi qua Zalo" (BR-30) | MVP-1 |
| FR-ROOM-07 (1.1) | Trang Hóa đơn: bảng hóa đơn có chú thích màu trạng thái (BR-04); chọn nhiều để gửi; khung chi tiết từng dòng phí | MVP-1 |
| FR-ROOM-08 (1.1) | Trang Thu tiền: tổng đã thu, còn phải thu; ghi tiền mặt; danh sách tiền vào; còn nợ theo phòng; nút nhắc qua Zalo | MVP-1 |
| FR-ROOM-09 (1.1) | Trả phòng 5 bước mở từ nút trên dòng phòng: người làm thủ tục; báo trước hay không báo (BR-36); kiểm đồ đạc đối chiếu ảnh trước/sau (BR-31); chốt số cuối; tất toán (BR-06, BR-24, BR-25, BR-26). Chỉ xác nhận được khi đã có người kiểm phía chủ nhà và người thuê xác nhận | MVP-1 (nâng từ Nên có) |
| FR-ROOM-10 | Lưu ảnh hợp đồng, nhắc xem giá sau 12 tháng (BR-07) | Để sau |
| FR-ROOM-11 | Chia tiền điện theo hóa đơn điện lực, có ngày đầu và ngày cuối; hiển thị chênh lệch (BR-14, BR-21) | MVP-1 |
| FR-ROOM-12 (1.1) | Kết nối ngân hàng, tự ghép tiền theo mã chuyển khoản; hàng chờ ghép có gợi ý theo số tiền và số điện thoại (BR-38) | MVP-2 |
| FR-ROOM-13 (1.1) | Người thuê chụp đồng hồ, app đọc số; chủ nhà duyệt số chưa chắc chắn hoặc bất thường; nhắc phòng chưa gửi (BR-37) | MVP-2 |
| FR-ROOM-14 (1.1) | Trang Giá đền đồ đạc: chủ hộ đặt giá mua, năm mua, hao mòn, mức giữ tối thiểu, phí sửa; app tính tiền đền khi mất (BR-32) | MVP-1 |
| FR-ROOM-15 (1.1) | Khóa bảng giá đền 365 ngày sau mỗi lần đổi, có thông báo đỏ đếm ngược; được thêm món mới trong lúc khóa; không có chức năng giảm giá riêng (BR-32) | MVP-1 |
| FR-ROOM-16 (1.1) | Khi lưu giá đền: chọn "chỉ áp cho người thuê mới" hoặc "đề nghị người đang ở đồng ý"; người thuê trả lời trên điện thoại; 7 ngày không trả lời thì giữ giá cũ; nhật ký thay đổi giá không xóa được (BR-34) | MVP-1 |
| FR-ROOM-17 | Báo sự cố từ người thuê; thông báo chung cho cả nhà trọ | Để sau |

### 3.4 Sổ thu chi (EXP)

| Mã | Yêu cầu | Ưu tiên |
| --- | --- | --- |
| FR-EXP-01 (1.1) | Mỗi tài khoản một sổ riêng (BR-29). Ghi khoản Chi (giờ, mua gì, nhóm, số tiền) và khoản Thu (ai gửi, nguồn, số tiền) | MVP-1 |
| FR-EXP-02 (1.1) | Thay thế FR-EXP-02 cũ (tiền phòng tự vào sổ). Tự tổng kết ngày lúc 22:00 và gửi thông báo | MVP-1 |
| FR-EXP-03 (1.1) | Tổng tháng: thu, chi, còn dư; lịch tháng có chấm màu theo ngày; **lọc theo tháng** bằng nút ‹ › và ô chọn tháng; không chọn được tháng chưa tới | MVP-1 |
| FR-EXP-04 (1.1) | Khoản đã ghi sửa được trong 3 ngày, sau đó khóa; ghi lại mọi lần sửa (BR-28) | MVP-1 |
| FR-EXP-05 | Báo cáo tháng theo nhóm chi | MVP-1 |
| FR-EXP-06 | Bật "chia sẻ với gia đình" để có báo cáo chung | Để sau |
| FR-EXP-07 | Ngân sách tháng, quỹ tiết kiệm, ghi bằng giọng nói | Để sau |

### 3.5 Phía người thuê (TEN)

| Mã | Yêu cầu | Ưu tiên |
| --- | --- | --- |
| FR-TEN-01 (1.1) | Trang người thuê tập trung vào hóa đơn và trả tiền: hóa đơn kỳ này, lịch sử, cọc, bản cam kết bàn giao, nhật ký giá đền áp cho phòng mình | MVP-1 |
| FR-TEN-02 | Xem hóa đơn chi tiết (chỉ số cũ, mới, từng khoản, số ngày tính), quét QR để trả | MVP-1 |
| FR-TEN-03 (1.1) | Ký bản cam kết bàn giao và xác nhận biên bản trả phòng bằng mã | MVP-1 |
| FR-TEN-04 (1.1) | Trả lời đề nghị đổi giá đền: xem giá đã ký và giá mới, chọn Đồng ý (xác nhận bằng mã) hoặc Không đồng ý (BR-34) | MVP-1 |
| FR-TEN-05 (1.1) | Báo trả phòng trên điện thoại | MVP-1 |
| FR-TEN-06 (1.1) | Chụp đồng hồ gửi số điện nước (BR-37) | MVP-2 |
| FR-TEN-07 | Sổ thu chi riêng của người thuê | Để sau (hạ từ Phải có) |

### 3.6 Gói và thanh toán gói (SUB)

| Mã | Yêu cầu | Ưu tiên |
| --- | --- | --- |
| FR-SUB-01 (1.1) | Tài khoản mới dùng thử 2 tháng; mỗi số điện thoại một lần | MVP-2 |
| FR-SUB-02 (1.1) | Hiện số ngày dùng thử còn lại và số phòng đang dùng / tối đa; nhắc khi còn 7 ngày và 1 ngày | MVP-2 |
| FR-SUB-03 (1.1) | Chọn gói và thời hạn theo bảng giá BA 6.2; thanh toán VietQR, tự kích hoạt | MVP-2 |
| FR-SUB-04 (1.1) | Hết thử chưa mua: chỉ xem và xuất Excel | MVP-2 |
| FR-SUB-05 (1.1) | Vượt số phòng thì chặn tạo phòng và mời nâng gói; nâng gói tính theo ngày còn lại; nâng Gói 2 lên Gói 1 giữ sổ cũ (BA 6.3) | MVP-2 |

### 3.7 Báo cáo và sao lưu (REP)

| Mã | Yêu cầu | Ưu tiên |
| --- | --- | --- |
| FR-REP-01 | Xuất Excel dữ liệu của hộ hoặc của sổ thu chi | MVP-1 |
| FR-REP-02 (1.1) | Báo cáo tiền phòng theo tháng, theo năm (thay cho việc ghi tiền phòng vào sổ thu chi) | MVP-1 |

### 3.8 Trang quản trị hệ thống (ADM)

Giữ nguyên FR-ADM-01 đến FR-ADM-10 của bản 1.0, chuyển hết sang **MVP-2**. Thiết kế: trang 17 của canvas.

Thêm FR-ADM-11 (1.1): quản trị không đặt và không sửa bảng giá đền của bất kỳ hộ nào (BR-33).

### 3.9 Thông báo (NOTI)

| Mã | Yêu cầu | Ưu tiên |
| --- | --- | --- |
| FR-NOTI-01 (1.1) | Chuông trên thanh trên của mọi trang, có số tin chưa đọc; bấm vào mở trang Thông báo | MVP-1 |
| FR-NOTI-02 (1.1) | Trang Thông báo: lọc theo nhóm (Tiền, Kỳ tính tiền, Người thuê, Tài khoản và thay đổi); đánh dấu đã đọc hết | MVP-1 |
| FR-NOTI-03 (1.1) | Cài đặt kênh nhận: trong app, Zalo, SMS, email; giờ yên lặng 22:00–7:00 (BR-39) | MVP-2 (trong app: MVP-1) |

**23 loại thông báo (đã duyệt 17/12/2026)**

| Nhóm | Thông báo | Khi nào | Gửi tới | Kênh | Mức |
| --- | --- | --- | --- | --- | --- |
| Tiền | Người thuê đã chuyển khoản | Tiền vào khớp hóa đơn | Chủ hộ, người nhà được thu tiền | Trong app, Zalo | Thường |
| Tiền | Tiền vào chưa ghép được | Sai nội dung, không đoán được phòng | Chủ hộ | Trong app, Zalo | Cần xử lý |
| Tiền | Trả thiếu | Số tiền nhỏ hơn hóa đơn | Chủ hộ | Trong app | Cần xử lý |
| Tiền | Hóa đơn quá hạn | Sáng ngày sau hạn đóng | Chủ hộ; người thuê nhận lời nhắc | Trong app, Zalo | Cần xử lý |
| Kỳ tính tiền | Sắp đến ngày chốt số | Trước ngày chốt 2 ngày | Chủ hộ; người thuê nhận lời nhắc chụp số | Trong app, Zalo | Thường |
| Kỳ tính tiền | App đọc số chưa chắc, cần duyệt | Chắc dưới 90% hoặc số bất thường | Chủ hộ | Trong app | Cần xử lý |
| Kỳ tính tiền | Phòng chưa gửi ảnh chỉ số | Hết ngày chốt | Chủ hộ | Trong app | Cần xử lý |
| Kỳ tính tiền | Còn hóa đơn nháp chưa gửi | Sau ngày chốt 1 ngày | Chủ hộ | Trong app | Thường |
| Người thuê | Người thuê báo trả phòng | Người thuê bấm báo | Chủ hộ | Trong app, Zalo | Cần xử lý |
| Người thuê | Người thuê đã mở hóa đơn | Lần đầu mở đường dẫn | Chủ hộ | Trong app | Nhẹ, gộp theo ngày |
| Tài khoản | Đổi mật khẩu thành công | Ngay khi đổi | Chính người đó | Trong app, SMS hoặc email | Bảo mật |
| Tài khoản | Đăng nhập từ máy lạ | Máy chưa từng đăng nhập | Chính người đó | Trong app, SMS hoặc email | Bảo mật |
| Tài khoản | Đổi số điện thoại hoặc email | Ngay khi đổi | Cả số/email cũ và mới | SMS, email | Bảo mật |
| Thay đổi | Đổi giá điện nước, phí | Ai đổi, đổi gì, áp dụng từ kỳ nào | Chủ hộ và người nhà | Trong app | Thường |
| Thay đổi | Chủ hộ sửa bảng giá đền | Ngay khi lưu | Người nhà; mọi người thuê đang ở | Trong app, Zalo | Cần xử lý |
| Thay đổi | Bảng giá đền sắp mở khóa | Trước 7 ngày và đúng ngày đủ 365 ngày | Chủ hộ | Trong app | Nhẹ |
| Thay đổi | Đề nghị người thuê đồng ý giá đền mới | Chủ hộ gửi đề nghị; nhắc lại sau 3 ngày | Người thuê đang ở; chủ hộ nhận kết quả | Trong app, Zalo | Cần xử lý |
| Thay đổi | Đổi quy định trả phòng, cọc | Ai đổi, đổi gì | Chủ hộ, người nhà; người thuê đang ở | Trong app, Zalo | Thường |
| Thay đổi | Người nhà sửa hoặc xóa hóa đơn | Ngay khi sửa | Chủ hộ | Trong app | Thường |
| Thay đổi | Người nhà nhận lời mời | Đăng nhập lần đầu | Chủ hộ | Trong app | Nhẹ |
| Gói | Dùng thử sắp hết | Còn 7 ngày và còn 1 ngày | Chủ hộ | Trong app, Zalo | Thường |
| Gói | Sắp vượt số phòng của gói | Thêm phòng chạm giới hạn | Chủ hộ | Trong app | Thường |
| Sổ thu chi | Tổng kết ngày | 22:00 mỗi ngày | Chủ sổ | Trong app | Nhẹ |

Ở MVP-1, mọi thông báo chỉ hiện trong app; nút "Gửi qua Zalo" là thao tác tay của chủ hộ. Kênh Zalo, SMS, email gửi tự động làm ở MVP-2.

## 4. Phân quyền

Mọi yêu cầu đến API đều được kiểm tra quyền ở máy chủ, không chỉ ẩn nút trên giao diện.

| Chức năng | Chủ hộ | Người nhà | Người thuê | Quản trị hệ thống |
| --- | --- | --- | --- | --- |
| Thiết lập nhà, bảng phí, cài đặt trả phòng | Có | Không | Không | Không |
| Nhập chỉ số, lập và gửi hóa đơn | Có | Khi được cấp quyền | Gửi ảnh chỉ số (MVP-2) | Không |
| Ghi nhận tiền, ghép tiền | Có | Khi được cấp quyền | Không | Không |
| Xem tất cả phòng, hóa đơn | Có | Có | Chỉ phòng mình | Không |
| Nhận người, trả phòng | Có | Khi được cấp quyền | Ký, xác nhận | Không |
| **Bảng giá đền đồ đạc** | **Sửa** | **Chỉ xem** | **Chỉ xem giá áp cho mình** | **Không** |
| Sổ thu chi | Chỉ sổ của mình | Chỉ sổ của mình | Chỉ sổ của mình (để sau) | Không |
| Mời người nhà, cấp quyền | Có | Không | Không | Không |
| Đặt lại mật khẩu người nhà, người thuê | Có | Không | Không | Không |
| Mua, gia hạn gói | Có | Không | Không | Kích hoạt tay (MVP-2) |
| Trang quản trị | Không | Không | Không | Có, tài khoản riêng |

**Quy tắc kỹ thuật**

- Mọi bản ghi nghiệp vụ gắn `household_id`. Truy vấn luôn lọc theo hộ của người gọi.
- Sổ thu chi gắn `owner_user_id`. Quyền xem sổ không suy ra từ vai trò trong hộ.
- Tài khoản người thuê gắn lượt thuê đang hiệu lực, chỉ truy vấn theo phòng của lượt đó.
- Đường dẫn xem hóa đơn và đường dẫn ký dùng mã ngẫu nhiên dài, có hạn. Mã chỉ mở đúng một hóa đơn hoặc một bản cam kết.
- Bảng giá đền bị khóa thì máy chủ từ chối mọi yêu cầu sửa các món đã có, kể cả của chủ hộ.

## 5. Yêu cầu dữ liệu

Dữ liệu tách theo hộ. Tiền lưu bằng số nguyên đồng (BIGINT). Bảng dưới đây chỉ liệt kê phần **thêm hoặc đổi** so với bản 1.0. Các thực thể khác giữ như cũ. ERD chi tiết cập nhật ở hạng mục 4 (sửa code).

| Thực thể | Thay đổi | Ghi chú |
| --- | --- | --- |
| users | Bỏ `birth_date`, `gender` (migration mới); thêm `email` không bắt buộc, `theme` (sáng/tối/theo máy), `effects_on` | Người thuê đăng nhập bằng số điện thoại |
| households | Bỏ ngày chốt khỏi thiết lập (ghi ở lần chốt đầu); thêm `rounding_mode` (none/total/line), `notice_days`, `min_stay_months`, `prepaid_refund_mode`, `checkout_cleaning_fee`, cấu hình kết nối ngân hàng mã hóa (MVP-2) | BR-18, BR-20, BR-26 |
| memberships | Quyền chi tiết: xem, thu tiền, nhập chỉ số, lập hóa đơn | FR-AUTH-03 |
| meters | Thêm `serial` | BR-37 |
| tenancies | Thêm `term_months` (trống = chưa xác định), `notice_type` (báo/không báo), `notice_date`, `penalty_percent`, `penalty_reason`, `settled_by`, `checkout_person` (người làm thủ tục) | BR-24, BR-35, BR-36 |
| handover_items (mới) | lượt thuê, tên đồ, số lượng, tình trạng lúc nhận, ghi chú lỗi có sẵn, ảnh lúc nhận, phí sửa và tiền đền lúc ký, tình trạng lúc trả, ảnh lúc trả, tiền tính | BR-31 |
| handover_agreements (mới) | lượt thuê, loại (nhận phòng/trả phòng), chữ ký chủ hộ, chữ ký người thuê, thời điểm, mã xác nhận, tệp PDF, khóa | BR-31 |
| damage_prices (mới) | hộ, tên đồ, giá mua mới, năm mua, hao mòn %/năm, giữ tối thiểu %, phí sửa, ghi chú | BR-32 |
| damage_price_locks (mới) | hộ, ngày khóa, ngày mở | Khóa 365 ngày |
| damage_price_changes (mới) | hộ, người sửa, thời điểm, món, trường, giá cũ, giá mới, cách áp dụng | Nhật ký không xóa được (BR-34) |
| damage_price_proposals (mới) | thay đổi, lượt thuê, trạng thái (chờ/đồng ý/không đồng ý/hết hạn), hạn trả lời, thời điểm trả lời | BR-34 |
| meter_photos (mới, MVP-2) | đồng hồ, kỳ, người chụp, ảnh, số đọc được, độ chắc chắn, trạng thái (tự cập nhật/chờ duyệt/đã duyệt) | BR-37 |
| utility_bills | Thêm ngày đầu, ngày cuối | BR-14 |
| invoices | Thêm `transfer_code` duy nhất, `public_token`, trạng thái Đã hủy; Quá hạn là trường tính | BR-04, BR-05, BR-30 |
| payments | Thêm nguồn (tiền mặt / chuyển khoản tự ghép / chủ hộ ghép), người ghép | BR-38 |
| bank_transactions | Thêm trạng thái hàng chờ, gợi ý hóa đơn | BR-38 |
| tenancy_balances (mới) | lượt thuê, số dư (trả thừa), lịch sử | BR-04 |
| expense_books | Gắn `owner_user_id`, bỏ gắn hộ | BR-29 |
| transactions | Thêm `direction` (thu/chi), `payer_name` cho khoản thu, `locked_at` (sau 3 ngày), lịch sử sửa | BR-28 |
| daily_summaries (mới) | sổ, ngày, tổng thu, tổng chi | Tổng kết 22:00 |
| notifications | Thêm `group`, `level`, `channel`, `quiet_hours_delivered_at` | BR-39 |
| password_reset_codes (mới, MVP-2) | người dùng, kênh, mã băm, hết hạn, số lần sai | BR-41 |

## 6. Yêu cầu phi chức năng

| Mã | Nhóm | Yêu cầu |
| --- | --- | --- |
| NFR-01 | Hiệu năng | Trang mở dưới 2 giây; lập hóa đơn cho 10 phòng dưới 3 giây |
| NFR-02 (1.1) | Tương thích | **Giai đoạn hiện tại:** Chrome và Edge trên máy tính, màn 1440px và 1280px. Điện thoại (Chrome Android, Safari iPhone, PWA) kiểm sau |
| NFR-03 (1.1) | Dễ dùng | Tiếng Việt; chữ thân tối thiểu 15–16px; nút cao tối thiểu 44px; tương phản chữ tối thiểu 4,5:1. 5 việc chính và số thao tác tối đa: nhập chỉ số (3), gửi hóa đơn (2), ghi đã thu (2), xem ai chưa đóng (1), ghi một khoản chi (3) |
| NFR-04 | Bảo mật | HTTPS; mật khẩu băm bằng bcrypt hoặc Argon2; token có hạn; khóa tạm sau 5 lần đăng nhập sai; xác thực chữ ký thông báo tiền về |
| NFR-05 (1.1) | Riêng tư | Chỉ thu thông tin cần thiết (bỏ ngày sinh, giới tính); có điều khoản sử dụng và chính sách bảo mật trước MVP-2; ảnh đồ đạc, ảnh đồng hồ chỉ người trong hộ và người thuê của phòng đó xem được |
| NFR-06 (1.1) | Sao lưu | Sao lưu tự động hằng ngày ra nơi lưu trữ khác máy chủ, giữ 30 bản; thử khôi phục mỗi tháng |
| NFR-07 (1.1) | Ghi vết | Ghi nhật ký cho hóa đơn, thanh toán, phân quyền, giá phí, giá đền, tất toán, chỉ số sửa tay |
| NFR-08 | Đúng số liệu | Tiền bằng số nguyên đồng; kiểm thử tự động mọi công thức: hóa đơn, tính theo ngày, đồng hồ chung, làm tròn, tất toán 3 mức phạt, tiền đền theo hao mòn |
| NFR-09 | Bảo trì | Router → Service → Repository → Model; migration Alembic; Docker |
| NFR-10 | Mở rộng | Thêm hộ mới hoặc nhà cấu trúc khác không cần sửa code; không ghi cứng giá trị của nhà nào |
| NFR-11 (1.1) | Trang chưa làm | Mục chưa làm ẩn khỏi menu; trang chưa xong trả 404 cho đường dẫn gõ tay |
| NFR-12 (1.1) | Chuyển động | Hiệu ứng tắt được; tôn trọng cài đặt giảm chuyển động của máy |

## 7. Phạm vi, tiêu chí nghiệm thu, câu hỏi mở

**MVP-1** (nhà mình dùng thật) gồm:
- AUTH-01 đến 06;
- SET-01 đến 13;
- ROOM-01 đến 09, ROOM-11, ROOM-14 đến 16;
- EXP-01 đến 05;
- TEN-01 đến 05;
- REP-01, 02;
- NOTI-01, 02.

**MVP-2** (mở cho xóm) gồm:
- AUTH-07 đến 09;
- ROOM-12, 13;
- TEN-06;
- SUB-01 đến 05;
- ADM;
- NOTI-03;
- bảng giá trước đăng nhập.

**Tiêu chí nghiệm thu (dữ liệu nhà mẫu của bản thiết kế)**

Hóa đơn và kỳ

- ☐ Hóa đơn P3 kỳ 11/2026 (150 số điện × 3.500đ, 9 khối nước × 15.000đ, rác wifi 30.000đ, chênh lệch điện 2.000đ) ra đúng 3.692.000đ
- ☐ Tổng phải thu kỳ 11/2026 của 8 hóa đơn ra 23.751.500đ
- ☐ Hộ chốt ngày 10, tiền phòng 2.000.000đ, vào ở 16/1: kỳ 10/1–9/2 (31 ngày), ở 25 ngày, tiền phòng 1.612.903đ (không làm tròn) hoặc 1.613.000đ (tròn từng dòng)
- ☐ Ngày chốt 31 gặp tháng 2 thì lấy ngày cuối tháng 2
- ☐ Bấm lập hóa đơn hai lần không sinh hai hóa đơn cho một phòng
- ☐ Phòng người nhà không sinh hóa đơn tiền phòng
- ☐ Đồng hồ chung chia 3 phòng: tổng các phần bằng đúng tổng
- ☐ Hóa đơn điện lực 1.000.000đ, tổng tiền điện thu từ các phòng 900.000đ: app hiển thị chênh lệch 100.000đ

Thu tiền

- ☐ Ghi tiền mặt 1.000.000đ cho hóa đơn 2.650.000đ: hóa đơn chuyển Trả một phần, còn nợ 1.650.000đ
- ☐ Quá hạn đóng mà chưa thu đủ: hóa đơn hiện cờ Quá hạn màu đỏ
- ☐ Trả thừa 50.000đ: số dư 50.000đ tự trừ vào hóa đơn kỳ sau
- ☐ (MVP-2) Chuyển khoản đúng mã: hóa đơn chuyển Đã thu trong 1 phút. Chuyển sai nội dung: vào hàng chờ, có gợi ý phòng

Trả phòng

- ☐ Ở 10 tháng, báo trước 30 ngày, cọc 2.800.000đ, nợ kỳ cuối 422.000đ, phí vệ sinh 150.000đ, đồ đạc như cũ: hoàn 2.228.000đ
- ☐ Cùng trường hợp nhưng không báo, phạt 100%: hoàn 0đ, người thuê trả thêm 572.000đ
- ☐ Không báo, có lý do, phạt 50%: hoàn 828.000đ; chọn 50% mà không ghi lý do thì không xác nhận được
- ☐ Thêm máy lạnh hư (phí sửa 300.000đ) vào trường hợp đầu: hoàn 1.928.000đ
- ☐ Ở 4 tháng (P9, cọc 2.200.000đ, nợ 275.000đ, phí vệ sinh 150.000đ): không hoàn cọc, không hiện mức phạt, người thuê trả thêm 425.000đ
- ☐ Tủ lạnh có "Lỗi có sẵn" lúc nhận: không tính đền khi trả phòng
- ☐ Chưa đánh dấu người thuê đã cùng kiểm đồ đạc thì nút Xác nhận trả phòng bị khóa
- ☐ Trả trước kỳ 1/3–31/3 2.000.000đ, trả phòng 20/3, hộ chọn hoàn theo ngày: dòng hoàn −774.194đ

Giá đền

- ☐ Máy lạnh 7.500.000đ, mua 2024, hao mòn 10%/năm, giữ tối thiểu 30%: đền khi mất năm 2026 là 6.000.000đ; năm mua 2017 là 2.250.000đ
- ☐ Lưu thay đổi giá: bảng khóa 365 ngày, hiện thông báo đỏ "Còn 365 ngày"
- ☐ Đang khóa: gọi API sửa giá món cũ bị từ chối, kể cả với chủ hộ; thêm món mới được; khóa vẫn giữ ngày mở cũ
- ☐ Người nhà gọi API sửa giá đền bị từ chối
- ☐ Người thuê đã ký giá máy lạnh 5.600.000đ; chủ hộ đổi thành 6.000.000đ và chọn "chỉ áp cho người thuê mới": khi người đó trả phòng, app vẫn tính 5.600.000đ
- ☐ Gửi đề nghị, người thuê không trả lời 7 ngày: giữ giá cũ

Sổ thu chi, tài khoản, quyền

- ☐ Chủ hộ không xem được sổ thu chi của người nhà; gọi API bị từ chối
- ☐ Khoản chi ghi 3 ngày trước sửa được; 4 ngày trước bị khóa
- ☐ Tiền phòng thu được không xuất hiện trong sổ thu chi
- ☐ Tìm "654" ra P3, "quy" ra phòng của Quý, "p1" ra P1 và P10
- ☐ Đổi mật khẩu xong, phiên đăng nhập ở máy khác bị đăng xuất
- ☐ Thiết lập được một nhà khác hẳn nhà mẫu (dãy trọ 1 tầng, 12 phòng, không đồng hồ nước, nước 100.000đ/người) mà không sửa code
- ☐ (MVP-2) Quản trị mở chi tiết một hộ: không thấy hóa đơn, người thuê, sổ thu chi, giá đền

**Câu hỏi mở**

| Câu hỏi | Đề xuất hiện tại |
| --- | --- |
| Đọc số bằng ảnh có làm ngay MVP-1 không? | MVP-2; MVP-1 nhập tay cả bảng |
| Kết nối ngân hàng tự ghép tiền có làm ngay MVP-1 không? | MVP-2; MVP-1 bấm ghi nhận tiền |
| Email đăng ký có bắt buộc không? | Không bắt buộc; không có email thì chỉ lấy lại mật khẩu qua SMS |
| Người thuê không đồng ý giá đền mới thì chủ hộ có được nhắc gì thêm? | Chỉ giữ giá cũ, không nhắc thêm |
| Mức giá điện tối đa được thu của người thuê (văn bản gốc, ngày hiệu lực) | Người làm app tra văn bản gốc trước khi làm cảnh báo BR-09 |
| Bảng màu chế độ Tối | Làm bản demo trang chủ để duyệt trước khi áp toàn bộ |

## 8. Phụ lục: thiết kế giao diện (đã duyệt 17/12/2026)

Bản thiết kế: [canvas "Khung giao diện máy tính"](https://claude.ai/artifact/JTdrepmcEWeLxebbrpAqxg). Mọi trang mới dựng trên khung này.

**Khung chung**
- Menu trái cố định, chia 3 nhóm:
  - nhóm đầu không có tên: Trang chủ, Phòng và người thuê, Nhập chỉ số, Hóa đơn, Thu tiền;
  - Của riêng bạn: Sổ thu chi;
  - Quản lý: Báo cáo, Giá đền đồ đạc, Cài đặt nhà.
- Ô người dùng ở cuối menu.
- Thanh trên của trang gồm: tiêu đề, dòng mô tả, chọn kỳ (‹ Kỳ 11/2026 ›), chuông có số tin chưa đọc, nút bật/tắt hiệu ứng.
- Nội dung chiếm hết bề ngang. Bảng rộng cuộn ngang trong khung riêng.

**Bảng màu A "Bạc hà tươi"**
- Màu chính #0F7A57, màu nhấn #FF8A65, màu nhạt #E3F5EC, nền #F5FBF8, chữ #10241C.
- Font Be Vietnam Pro. Không dùng emoji.

**Màu trạng thái**

| Trạng thái | Nền | Chữ |
| --- | --- | --- |
| Nháp | #EEF1EF | #3F4A45 |
| Đã gửi, chờ thu | #DBEAFE | #1E40AF |
| Trả một phần | #FEF3C7 | #92400E |
| Đã thu | #DCFCE7 | #166534 |
| Quá hạn | #FEE2E2 | #991B1B |

**17 trang**

1. Trang chủ – Việc của kỳ
2. Phòng và người thuê
3. Trả phòng
4. Nhận người vào ở
5. Chỉ số điện nước (chủ nhà duyệt ảnh)
6. Người thuê chụp số (điện thoại)
7. Hóa đơn
8. Thu tiền
9. Thông báo
10. Sổ thu chi
11. Cài đặt nhà
12. Trang mở đầu và bảng giá
13. Đăng ký
14. Quên mật khẩu
15. Giá đền đồ đạc
16. Người thuê nhận đề nghị đổi giá (điện thoại)
17. Quản trị hệ thống (MVP-2): menu màu tối, tài khoản riêng; 7 mục Tổng quan, Danh sách hộ, Kích hoạt và gia hạn tay, Đối soát tiền gói, Hỗ trợ tài khoản, Bảng giá gói, Nhật ký quản trị
