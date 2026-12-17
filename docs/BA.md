# BA – Ứng dụng Sổ tay tài chính gia đình

Bản 1.1 · 17/12/2026 (sửa sau rà soát cùng ngày) · @TuanPham

Phân tích nghiệp vụ. Đặc tả yêu cầu phần mềm nằm trong [SRS.md](SRS.md). Danh sách thay đổi so với bản 1.0 nằm trong [THAY-DOI-1.1.md](THAY-DOI-1.1.md).

**Bản 1.1 (17/12/2026)** ghi lại các quyết định của chủ dự án sau đợt rà soát 34 vấn đề (hạng mục 1) và đợt duyệt khung giao diện máy tính (hạng mục 3):

- Hoàn cọc theo 3 mức phạt.
- Tiền phòng tính theo tháng lịch; ngày chốt chỉ dùng cho điện nước.
- Sổ chi tiêu thành sổ thu chi riêng từng người.
- Gửi hóa đơn qua Zalo.
- Hai gói dịch vụ, có bảng giá mới.
- Trả phòng có kiểm đồ đạc và bản cam kết.
- Giá đền đồ đạc khóa 365 ngày.
- Thu tiền, thông báo, quên mật khẩu, giao diện sáng/tối.

Bản thiết kế giao diện được duyệt: [canvas "Khung giao diện máy tính"](https://claude.ai/artifact/JTdrepmcEWeLxebbrpAqxg) (16 trang).

# Phần I – Phân tích nghiệp vụ (BA)

## 1. Tổng quan dự án

Sổ tay tài chính gia đình (tên hiển thị trong app: **Sổ tay Nhà mình**, tên tiếng Anh: **NestBook**) là một Web App (PWA) thay sổ ghi tay. App có hai phân hệ:

- **Sổ tiền phòng:** cho hộ có phòng cho thuê. Gồm phòng, người thuê, điện nước, hóa đơn, thu tiền, trả phòng.
- **Sổ thu chi:** cho mọi người. Mỗi tài khoản một sổ riêng, ghi khoản thu và khoản chi sinh hoạt hằng ngày.

Bản đầu phục vụ nhà người làm dự án (4 lầu, 10 phòng). Sau đó app mở rộng cho các nhà trong xóm.

**Bối cảnh**

- Nhiều hộ cho thuê phòng nhỏ vẫn ghi sổ tay: tự đọc đồng hồ, tự cộng tiền, tự nhắc từng phòng.
- Người thuê ngày càng trả tiền bằng chuyển khoản, nhưng chủ nhà phải tự dò sao kê.
- Chủ trọ và người thuê ở Việt Nam liên lạc chủ yếu qua Zalo; nhiều người thuê sẽ không cài app.
- Gia đình chi tiêu theo cảm tính, cuối tháng không biết tiền đi đâu.
- Quy định về giá điện thu của người thuê được siết chặt từ 25/5/2026.

**Mục tiêu**

| Mục tiêu | Chỉ số đo |
| --- | --- |
| Lập hóa đơn nhanh | Lập và gửi xong hóa đơn cho 10 phòng trong tối đa 15 phút mỗi tháng |
| Không sai sót | 0 hóa đơn sai công thức trong 2 kỳ dùng thử tại nhà |
| Biết ngay phòng chưa đóng | Trạng thái nợ cập nhật trong 1 phút sau khi nhận chuyển khoản (khi đã kết nối ngân hàng) |
| Trả phòng không tranh cãi | Mọi lần trả phòng có biên bản đồ đạc, ảnh trước/sau và bản tất toán người thuê đã xem |
| Gia đình biết tiền đi đâu | Mỗi người xem được tổng thu, tổng chi theo nhóm của tháng |
| Mở rộng ra xóm | 10 hộ dùng thử và ít nhất 5 hộ trả phí sau 6 tháng |
| Dùng được cho mọi nhà | Thiết lập được nhà có cấu trúc khác nhà mẫu mà không sửa code |

**Giai đoạn**

| Giai đoạn | Mục đích | Gồm |
| --- | --- | --- |
| MVP-1 | Nhà mình dùng thật | Tài khoản, thiết lập nhà, phòng và người thuê, chỉ số, hóa đơn, gửi qua Zalo, ghi đã thu, trả phòng, giá đền, sổ thu chi, trang người thuê xem hóa đơn, thông báo trong app |
| MVP-2 | Mở cho xóm | Gói và thanh toán gói, trang quản trị, kết nối ngân hàng tự ghép tiền, đọc số từ ảnh, thông báo qua Zalo/SMS/email, quên mật khẩu qua SMS/email |

**Phạm vi**

| Trong phạm vi (bản 1) | Ngoài phạm vi (để sau) |
| --- | --- |
| Sổ tiền phòng: phòng, người thuê, điện nước, hóa đơn, thu tiền, cọc, trả phòng | App trên Google Play và App Store |
| Sổ thu chi riêng từng người | Ghi chi tiêu bằng giọng nói |
| Tài khoản riêng cho người nhà; người thuê đăng nhập bằng số điện thoại | Kế toán, kê khai thuế đầy đủ |
| Thiết lập nhà linh hoạt cho mọi hộ | Ví điện tử, thanh toán thẻ |
| VietQR, gửi hóa đơn qua Zalo, hai gói dịch vụ, dùng thử 2 tháng | Báo sự cố, thông báo chung cho cả nhà trọ |
| Đọc chỉ số điện nước từ ảnh (MVP-2) | Giao diện tối áp dụng toàn bộ màn (sau khi duyệt bảng màu tối) |

## 2. Các bên liên quan và vai trò người dùng

App có 5 vai trò. Người thuê dùng miễn phí. Người trả phí là chủ hộ (Gói 1) hoặc người dùng sổ thu chi (Gói 2).

| Vai trò | Ai (nhà mẫu) | Nhu cầu chính | Phạm vi dữ liệu |
| --- | --- | --- | --- |
| Chủ hộ | Ba | Tính tiền phòng, thu tiền, trả phòng, đặt giá đền, mua gói | Toàn bộ dữ liệu nhà trọ của hộ; sổ thu chi của chính mình |
| Người nhà | Mẹ, Tuấn, em gái | Cùng làm việc nhà trọ theo quyền được cấp | Nhà trọ: theo quyền chủ hộ cấp (xem, thu tiền, nhập chỉ số, lập hóa đơn). Giá đền: chỉ xem. Sổ thu chi: chỉ sổ của mình |
| Người thuê | 8 phòng đang thuê (P1–P3, P5–P9) | Xem và trả hóa đơn, chụp số điện nước, ký biên bản, trả lời đề nghị đổi giá | Chỉ phòng mình |
| Người dùng Gói 2 | Bất kỳ ai | Ghi thu chi cá nhân, gia đình | Chỉ sổ của mình |
| Quản trị hệ thống | Tài khoản "Tuấn – quản trị", **tách riêng** khỏi tài khoản người nhà | Theo dõi các hộ, gói, đối soát tiền gói, hỗ trợ tài khoản | Thông tin hộ, chủ hộ, gói; không xem hóa đơn, người thuê, sổ thu chi, không đặt hay sửa giá của nhà nào |

**Bên ngoài hệ thống:**
- Ngân hàng và dịch vụ báo biến động số dư (ví dụ SePay, Casso) báo tiền về.
- Zalo là kênh gửi hóa đơn và lời nhắc.
- Nhà mạng gửi SMS mã xác thực.
- Dịch vụ đọc chữ trong ảnh (OCR) đọc chỉ số đồng hồ.
- Điện lực quy định mức giá điện tối đa được thu của người thuê.

## 3. Hiện trạng và vấn đề (As-Is)

| Vấn đề hiện tại | Hậu quả |
| --- | --- |
| Ghi sổ giấy | Dễ mất sổ, khó tra lại các tháng trước |
| Tính tay điện, nước, wifi, rác, giữ xe cho từng phòng | Tốn thời gian, dễ cộng sai |
| Nhớ ai đã đóng bằng trí nhớ và tin nhắn | Sót phòng chưa đóng, ngại nhắc |
| Nhận cả tiền mặt lẫn chuyển khoản, người thuê ghi sai nội dung | Phải dò sao kê, khó đối soát |
| Trả phòng không có biên bản đồ đạc, không có ảnh lúc nhận | Cãi nhau về hư hỏng, khó trừ cọc |
| Chủ nhà đổi giá đền tùy lúc | Người thuê không biết, mất lòng tin |
| Chi tiêu gia đình theo cảm tính | Không biết mỗi tháng tiêu bao nhiêu, vào đâu |
| Giá điện thu của người thuê tự đặt | Có thể bị phạt 20–30 triệu đồng nếu cao hơn mức quy định ([Nghị định 133/2026/NĐ-CP](https://luatvietnam.vn/tin-van-ban-moi/tu-25-5-2026-chu-nha-thu-tien-dien-cua-nguoi-thue-cao-hon-quy-dinh-bi-phat-den-30-trieu-dong-186-108536-article.html)) |

## 4. Quy trình nghiệp vụ mong muốn (To-Be)

### 4.1 Chu kỳ thu tiền hằng tháng ("Việc của kỳ")

Trang chủ của chủ hộ là danh sách "Việc của kỳ". Các bước làm từ trên xuống, bước nào xong thì app tự đánh dấu.

1. **Chốt số điện nước.**
   - Mặc định chủ nhà nhập tay cả bảng.
   - MVP-2: người thuê chụp đồng hồ, app tự đọc số (BR-37).
2. **Nhập hóa đơn điện lực** của nhà, nếu hộ dùng cách chia theo hóa đơn điện lực hoặc muốn xem phần chênh lệch (BR-14, BR-21).
3. **Lập và xem trước hóa đơn.** Hóa đơn nháp của mỗi phòng đã có sẵn tiền phòng tháng này và phí cố định tháng trước; nhập chỉ số xong thì điện nước tự vào cùng hóa đơn. Mỗi phòng một hóa đơn tổng mỗi tháng (BR-11).
4. **Gửi hóa đơn.** Mỗi hóa đơn có đường dẫn riêng kèm VietQR. Chủ nhà bấm "Gửi qua Zalo" (BR-30).
5. **Theo dõi thu tiền.**
   - Tiền mặt: bấm ghi nhận.
   - Chuyển khoản: app tự ghép khi đã kết nối ngân hàng (BR-38). Khoản không ghép được nằm ở hàng chờ để chủ nhà ghép tay.
   - Quá hạn đóng thì hóa đơn chuyển màu đỏ, app nhắc.

### 4.2 Bắt đầu dùng (một lần)

1. Người dùng xem trang giới thiệu và bảng giá. Bấm đăng ký thì chọn một trong hai nhánh:
   - **"Tôi có nhà cho thuê"** (Gói 1);
   - **"Chỉ ghi thu chi"** (Gói 2, không phải thiết lập nhà).
2. Tài khoản mới được dùng thử miễn phí 2 tháng. Mỗi số điện thoại chỉ dùng thử một lần.
3. Gói 1 thiết lập nhà gồm: cấu trúc (dãy, lầu, phòng), bảng phí và loại xe, đồng hồ, cài đặt trả phòng và cọc. Thiết lập nhà **không hỏi ngày chốt**: ngày chốt được ghi ở lần chốt số đầu tiên (BR-27).
4. Chủ hộ lập **bảng giá đền đồ đạc** (BR-32).
5. Nhận người vào ở từng phòng (4.3).

### 4.3 Nhận người vào ở

1. Nhập người thuê: họ tên, số điện thoại (dùng để đăng nhập), số người ở.
2. Nhập ngày vào ở. **Thời hạn ở là tùy chọn:** "Chưa xác định" (mặc định) hoặc "Có thời hạn" kèm số tháng (BR-35).
3. Nhập giá phòng và tiền cọc.
4. **Chụp đồng hồ điện, nước lúc nhận phòng.** Ảnh và số đọc được là số đầu kỳ và là mốc nhận diện đồng hồ (BR-37).
5. **Kiểm tra đồ đạc và cam kết bàn giao** (BR-31):
   - Chủ nhà và người thuê cùng kiểm từng món, chụp ảnh lúc nhận.
   - Món có lỗi sẵn thì ghi "Lỗi có sẵn" kèm mô tả.
   - Giá đền lấy từ bảng giá đền đang hiệu lực.
   - Hai bên ký bản cam kết. Người thuê ký trên máy chủ nhà, hoặc mở đường dẫn gửi qua Zalo và xác nhận bằng mã.
   - Ký xong, app lưu bản cam kết kèm ảnh, gửi cho người thuê và khóa lại.
6. App tạo tài khoản người thuê và gửi đường dẫn đăng nhập qua Zalo. Hóa đơn vào ở gồm tiền cọc và tiền phòng của tháng vào ở. Vào giữa tháng thì tính theo số ngày từ ngày vào đến hết tháng (BR-15).

### 4.4 Trả phòng

Trả phòng bắt đầu từ nút **"Trả phòng"** trên dòng của phòng trong danh sách phòng. Màn trả phòng có 5 bước.

1. **Ai làm thủ tục:**
   - Người đứng tên.
   - Người ở cùng phòng: ghi tên và số điện thoại.
   - Người được ủy quyền: chụp giấy ủy quyền.
   - Ngày trả phòng.
2. **Có báo trước không** (BR-36):
   - **Có báo trước:** nhập ngày báo, app so với số ngày phải báo trước của nhà.
   - **Không báo:** coi như báo trễ.
   - Báo trễ hoặc không báo thì áp mức phạt cọc (BR-24).
   - Ở chưa đủ thời gian tối thiểu thì không hoàn cọc (BR-20).
3. **Kiểm đồ đạc** (BR-31, BR-32):
   - Đối chiếu ảnh lúc nhận với ảnh lúc trả cho từng món. Mỗi món chọn Như cũ / Hư hỏng / Mất.
   - Hư hỏng thì tính phí sửa; mất thì tính tiền đền theo giá trong bản cam kết đã ký. Lỗi có sẵn không tính.
   - Phải có người kiểm tra phía chủ nhà, và người thuê xác nhận đã cùng kiểm thì mới xác nhận trả phòng được.
4. **Chốt số điện nước cuối.**
5. **Tất toán** (BR-06, BR-25, BR-26):
   - Số hoàn = cọc − phạt cọc − nợ kỳ cuối − đền đồ đạc − phí vệ sinh ± tiền phòng trả trước.
   - Số dương thì hoàn cho người thuê. Số âm thì người thuê trả thêm.

Sau khi xác nhận:
- App lưu biên bản trả phòng (đồ đạc, ảnh, chữ ký).
- App gửi bản tất toán cho người thuê qua Zalo.
- Tài khoản người thuê chuyển sang chỉ xem lịch sử.
- Phòng về trạng thái trống.

### 4.5 Đổi giá đền đồ đạc

1. Chỉ chủ hộ sửa được bảng giá đền. Người nhà và người thuê chỉ xem (BR-33).
2. Lưu thay đổi xong, bảng giá **khóa 365 ngày**. Đầu trang hiện thông báo đỏ đếm ngược. Đủ 365 ngày mới mở lại (BR-32).
3. Giá mới mặc định chỉ áp cho người nhận phòng sau. Muốn áp cho người đang ở thì gửi đề nghị: người thuê đồng ý (xác nhận bằng mã) mới áp. Sau 7 ngày không trả lời thì giữ giá cũ (BR-34).

### 4.6 Sổ thu chi hằng ngày

1. Mỗi người ghi khoản **chi** (mua gì, bao nhiêu, nhóm) và khoản **thu** (ai gửi, bao nhiêu).
2. 22:00 app tự tổng kết ngày và gửi thông báo.
3. Khoản đã ghi sửa được trong 3 ngày, sau đó khóa. Mọi lần sửa đều được ghi lại.
4. Lịch tháng lọc được theo tháng. Báo cáo tháng gồm tổng thu, tổng chi, chi theo nhóm.

### 4.7 Hết dùng thử

1. App nhắc khi còn 7 ngày và 1 ngày.
2. Người dùng chọn gói 1/3/6/12 tháng, quét VietQR; tiền về thì gói tự kích hoạt (MVP-2).
3. Không mua thì **chỉ xem và xuất Excel**. Người dùng không ghi mới được, không tạo hóa đơn mới được. Dữ liệu giữ nguyên.

## 5. Quy tắc nghiệp vụ

App chỉ cung cấp khung chung. Mỗi hộ tự khai báo cấu trúc nhà, đồng hồ, bảng phí, loại xe, giá đền, cài đặt trả phòng, và sửa được về sau. Không giá trị nào của một nhà cụ thể được ghi cứng trong app. Nhà mẫu (mục 5.7) chỉ là dữ liệu ví dụ và dữ liệu kiểm thử.

### 5.1 Cấu trúc nhà

Thứ bậc: Hộ → Khu/dãy (tùy chọn) → Lầu (tùy chọn) → Phòng. Nhà một dãy thì ẩn cấp dãy; dãy trọ một tầng thì ẩn cấp lầu. Mỗi phòng thuộc một trong bốn loại: cho thuê, người nhà (không tính tiền), trống, ngưng sử dụng.

|  | Nhà mẫu | Dãy trọ (ví dụ) | Khu trọ 2 dãy (ví dụ) |
| --- | --- | --- | --- |
| Cấu trúc | 1 dãy, 4 lầu, 10 phòng | 1 dãy, 1 tầng, 12 phòng | Dãy A 8 phòng, dãy B 6 phòng |
| Đồng hồ | Riêng từng phòng | Điện riêng; không có đồng hồ nước | Riêng từng phòng |
| Cấp hiện trên app | Lầu → Phòng | Chỉ Phòng | Dãy → Phòng |

### 5.2 Đồng hồ điện nước

Đồng hồ là đối tượng riêng, không mặc định mỗi phòng một cái. Mỗi đồng hồ có **số seri hoặc mã dán trên đồng hồ** để nhận diện khi chụp ảnh (BR-37).

| Kiểu | Cách tính | Ví dụ |
| --- | --- | --- |
| Riêng | Gắn một phòng; tiền = số tiêu thụ × đơn giá | Phòng cho thuê của nhà mẫu |
| Chung | Gắn nhiều phòng; chia đều, theo số người hoặc theo tỉ lệ (BR-13) | Phòng người nhà dùng chung đồng hồ với nhà |
| Không có đồng hồ | Khoản đó tính theo người, theo phòng hoặc khoán | Nước 100.000đ/người ở dãy trọ |

### 5.3 Khoản phí và cách tính

Mỗi khoản phí gồm: tên, cách tính, đơn giá, phạm vi áp dụng, bật/tắt, có tính theo ngày hay không.

| Cách tính | Công thức | Ví dụ |
| --- | --- | --- |
| Theo chỉ số | (Chỉ số mới − chỉ số cũ) × đơn giá | Điện, nước có đồng hồ |
| Chia theo hóa đơn điện lực | Số điện của phòng × đơn giá bình quân của kỳ (BR-14) | Điện |
| Theo người | Số người × đơn giá | Nước khoán theo người |
| Theo phòng | Số tiền cố định mỗi kỳ | Tiền phòng, wifi, rác |
| Theo xe | Σ (số xe từng loại × giá loại xe) (BR-16) | Giữ xe |
| Khoán | Số tiền cố định, chủ nhà sửa được từng kỳ | Phí vệ sinh chung |
| Khi trả phòng | Thu một lần lúc tất toán | Phí vệ sinh khi trả phòng |

Tiền cọc **không phải khoản phí**: cọc chỉ lưu ở lượt thuê và thu bằng hóa đơn vào ở.

Giá đặt theo ba cấp: chung của hộ, theo dãy hoặc lầu, riêng từng phòng. Cấp hẹp hơn ghi đè cấp rộng hơn (BR-02).

### 5.4 Tiền điện

App không tính giá bậc thang như điện lực. Mỗi đồng hồ điện chọn một trong hai cách:

- **Chia theo hóa đơn điện lực:** mỗi kỳ chủ nhà nhập tổng tiền, tổng số điện, ngày đầu và ngày cuối trên hóa đơn điện lực.
  - Đơn giá bình quân = tổng tiền ÷ tổng số điện.
  - Tiền điện phòng = số điện của phòng × đơn giá bình quân.
- **Đơn giá cố định:** chủ nhà tự đặt đơn giá mỗi số. App cảnh báo khi đơn giá vượt mức tối đa (BR-09).

Khi đã nhập hóa đơn điện lực, app luôn hiển thị phần chênh lệch (BR-21). App khuyên hộ đặt ngày chốt gần kỳ ghi số của điện lực, để hai khoảng thời gian khớp nhau.

### 5.5 Giữ xe theo loại xe

Mỗi hộ tự tạo danh sách loại xe và giá giữ xe của từng loại. Người thuê khai báo xe theo loại; biển số là tùy chọn.

### 5.6 Tháng tính tiền, ngày chốt và tính theo ngày

**Hai loại khoảng thời gian:**
- **Tháng tính tiền:** tháng lịch, ngày 1 đến ngày cuối tháng. Dùng cho tiền phòng (thu trước) và phí cố định (thu sau).
- **Kỳ chốt số:** từ lần chốt trước đến lần chốt này. Dùng cho điện nước và hóa đơn điện lực. Chữ "kỳ" trong tài liệu này luôn là kỳ chốt số; riêng "Việc của kỳ" là việc của tháng hiện tại.
- **Nợ kỳ cuối** (khi trả phòng) = điện nước từ lần chốt có số gần nhất đến chỉ số cuối (gồm cả phần chưa thu do "Gửi trước tiền phòng"), cộng các hóa đơn còn chưa trả. Tất cả nằm trên hóa đơn cuối.

**Tiền phòng tính theo tháng lịch** (BR-11): từ ngày 1 đến ngày 30 hoặc 31, tùy tháng. Phí cố định (rác, wifi, giữ xe, theo người) cũng tính theo tháng lịch nhưng **thu sau**, cùng điện nước.

**Điện nước tính theo ngày chốt** (BR-27):
- Ngày chốt là ngày chủ hộ đọc đồng hồ, do chủ hộ quy định và ghi ở lần chốt số đầu tiên.
- Ngày chốt 29–31 gặp tháng ngắn thì chốt vào ngày cuối tháng.
- Điện nước trên hóa đơn là số dùng giữa hai lần chốt.

**Tiền phòng thu trước; điện nước và phí cố định thu sau:**
- Lúc vào ở: thu cọc và tiền phòng của tháng vào ở. Vào giữa tháng thì tính theo ngày.
- Hóa đơn tháng lập sau ngày chốt, gồm tiền phòng của **tháng đang bắt đầu**, phí cố định của **tháng trước** và điện nước đã dùng đến lần chốt đó.
- Điện nước được tính lần đầu ở lần chốt thuộc **tháng sau tháng vào ở**. Lần chốt trong chính tháng vào ở không thu; số dùng được cộng vào lần sau.
- **Mỗi tháng một hóa đơn tổng.** Tiền phòng của tháng và phí cố định của tháng trước được ghi sẵn vào hóa đơn nháp. Đến ngày chốt, chủ hộ nhập chỉ số; app thêm điện nước vào **cùng hóa đơn đó** rồi gửi người thuê **một hóa đơn duy nhất**. Không tách tiền phòng và điện nước thành hai hóa đơn.
- **Phòng chưa có chỉ số ở ngày chốt** (ví dụ đồng hồ hư, người thuê đi vắng): hóa đơn chờ nhập số rồi mới gửi. Nếu chủ hộ cần thu tiền phòng trước, chủ hộ bấm "Gửi trước tiền phòng": hóa đơn tháng đó chỉ có tiền phòng và phí cố định của tháng trước, còn điện nước của lần chốt đó **không có số riêng** **không có số riêng**. Lần chốt sau đọc được một số gộp cho cả hai kỳ, nên hóa đơn tổng tháng sau có **một dòng điện nước gộp hai kỳ** (ví dụ "Điện nước 10/3–10/5"), tính theo đơn giá của kỳ sau. Vẫn không có hóa đơn thứ hai.
  - Nếu người thuê trả phòng trước khi có hóa đơn tháng sau, phần điện nước chưa thu được tính trên **hóa đơn cuối** (từ chỉ số có gần nhất đến chỉ số lúc trả phòng).

Ví dụ: chị Lan vào ở 1/3, chủ hộ chốt ngày 10, tiền phòng 2.000.000đ.
- Ngày 1/3: cọc + tiền phòng tháng 3 đủ 2.000.000đ.
- Ngày 10/3: không thu gì.
- Ngày 10/4: tiền phòng tháng 4 + rác, wifi, giữ xe tháng 3 + điện nước dùng từ 1/3 đến 10/4.

Ví dụ vào giữa tháng: vào ở 20/3 thì ngày vào đóng cọc + 12 ngày tiền phòng: 2.000.000 × 12 ÷ 31 = 774.194đ. Từ tháng 4 đóng đủ tháng.

**Hạn đóng** tính bằng số ngày sau khi gửi hóa đơn, do hộ cài đặt (nhà mẫu: 3 ngày). Hóa đơn gửi ngày 10/4 thì hạn là 13/4.

**Làm tròn** (BR-18): hộ chọn một trong ba cách:
- không làm tròn;
- làm tròn tổng hóa đơn đến 1.000đ;
- làm tròn từng dòng đến 1.000đ.

**Tính theo ngày** (BR-15): người vào hoặc ra giữa tháng thì mỗi khoản bật tính theo ngày = đơn giá tháng × số ngày ở trong tháng ÷ số ngày của tháng đó.

Ví dụ: tiền phòng 2.000.000đ, vào ở 16/1 (tháng 31 ngày) thì ở 16 ngày → 2.000.000 × 16 ÷ 31 = 1.032.258đ. Nếu bật làm tròn từng dòng: 1.032.000đ.

**Trả phòng giữa tháng đã trả trước** (BR-26): hộ cài đặt một lần "hoàn theo số ngày còn lại" hoặc "không hoàn". Khi trả phòng, chủ nhà vẫn đổi được cho riêng lượt đó, kèm ghi chú.

### 5.7 Ví dụ: bảng phí của nhà mẫu

| Khoản | Cách tính | Đơn giá |
| --- | --- | --- |
| Tiền phòng | Cố định theo phòng | 2.000.000 – 3.500.000đ tùy phòng |
| Điện | Đơn giá cố định | 3.500đ/số |
| Nước | (Chỉ số mới − chỉ số cũ) × đơn giá | 15.000đ/khối |
| Rác, wifi | Cố định theo phòng | 30.000đ/tháng |
| Giữ xe | Theo loại xe | Do hộ đặt |
| Phí vệ sinh khi trả phòng | Khi trả phòng | 150.000đ |

Đây là số liệu của bản thiết kế. Số liệu thật của nhà mẫu do chủ hộ nhập lúc thiết lập.

### 5.8 Công thức hóa đơn tháng

```
Tổng = Tiền phòng + Tiền điện + Tiền nước + Σ phí cố định + Σ (số xe từng loại × giá loại xe) + Chênh lệch điện (nếu hộ chọn chia)
```

Khoản bật tính theo ngày được nhân với (số ngày ở trong tháng ÷ số ngày của tháng). Làm tròn theo BR-18. Bảng số liệu kiểm thử đủ 7 hóa đơn nằm ở SRS mục 7.

Ví dụ P3 tháng 11/2026:
3.000.000 + 150 × 3.500 + 9 × 15.000 + 30.000 + 0 (xe) + 2.000 (chênh lệch điện) = **3.692.000đ**.

### 5.9 Quy tắc

Quy tắc mới hoặc viết lại trong bản 1.1 được đánh dấu **(1.1)**.

#### BR-01

Chỉ số mới của một đồng hồ phải lớn hơn hoặc bằng chỉ số cũ. Nếu nhỏ hơn (thay đồng hồ hoặc đồng hồ quay vòng về 0) thì bắt buộc nhập lý do và chỉ số đầu của đồng hồ mới.

#### BR-02

Giá riêng của phòng ghi đè giá theo dãy/lầu; giá theo dãy/lầu ghi đè giá chung của hộ.

#### BR-03

Hóa đơn đã gửi không sửa trực tiếp. Mọi thay đổi tạo bản điều chỉnh và lưu lịch sử.

#### BR-04 (1.1)

**Trạng thái hóa đơn:** Nháp → Đã gửi → Trả một phần → Đã thu.
- Hóa đơn nháp hủy được (trạng thái Đã hủy).
- "Quá hạn" **không phải trạng thái**: đó là cờ tính từ hạn đóng, gắn lên hóa đơn chưa thu đủ.
- Mỗi trạng thái có một màu riêng: Nháp xám, Đã gửi xanh dương, Trả một phần vàng, Đã thu xanh lá, Quá hạn đỏ.
- Trả thừa thì phần dư thành số dư của lượt thuê, tự trừ vào hóa đơn tháng sau.

#### BR-05 (1.1)

Mỗi hóa đơn có **mã chuyển khoản ngắn, duy nhất**. Mã VietQR có sẵn nội dung đó.
- App ghép chuyển khoản theo mã này (BR-38).
- Chống trùng theo mã giao dịch ngân hàng.

#### BR-06 (1.1)

Tiền cọc mặc định bằng 1 tháng tiền phòng và sửa được. Tiền cọc là **tiền giữ hộ**, không tính là thu nhập.

Khi trả phòng: số hoàn = cọc − phạt cọc (BR-24) − nợ kỳ cuối − đền đồ đạc (BR-31) − phí vệ sinh khi trả phòng ± tiền phòng trả trước (BR-26). Ở chưa đủ thời gian tối thiểu thì phạt cọc = toàn bộ cọc (BR-20).

#### BR-07 (1.1)

Thời hạn ở là tùy chọn (BR-35). Với hợp đồng không thời hạn, app nhắc chủ hộ xem lại giá phòng mỗi 12 tháng.

#### BR-08

Phòng người nhà, phòng trống và phòng ngưng sử dụng không tạo hóa đơn tiền phòng.

#### BR-09

Khi dùng đơn giá điện cố định, app cảnh báo nếu đơn giá cao hơn mức tối đa. Mức trần và ngày hiệu lực ghi theo văn bản gốc của cơ quan nhà nước; người làm app cập nhật khi văn bản đổi.

#### BR-10 (1.1)

Người thuê chỉ xem dữ liệu phòng mình. Sổ thu chi của mỗi tài khoản chỉ chủ sổ xem được (BR-29).

#### BR-11 (1.1)

Tiền phòng và phí cố định tính theo **tháng lịch** (ngày 1 đến ngày cuối tháng). Điện nước tính theo số dùng giữa hai lần chốt (BR-27). Tiền phòng **thu trước**; phí cố định và điện nước thu sau (mục 5.6). Mỗi tháng một hóa đơn tổng: tiền phòng ghi sẵn, đến ngày chốt thêm điện nước rồi gửi một lần (mục 5.6). Hạn đóng là số ngày sau khi gửi hóa đơn, do hộ cài đặt.

#### BR-12 (bỏ trong 1.1)

Bỏ. Tiền phòng thu được **không** tự ghi vào sổ thu chi. Tiền phòng xem ở báo cáo tiền phòng riêng của sổ tiền phòng.

#### BR-13 (1.1)

Đồng hồ chung chia số tiêu thụ cho các phòng gắn với đồng hồ theo cách chủ nhà chọn: chia đều, theo số người hoặc theo tỉ lệ. Phần dư do làm tròn dồn cho phòng có phần lẻ lớn nhất, để tổng các phần bằng đúng tổng.

#### BR-14 (1.1)

Chia theo hóa đơn điện lực: đơn giá bình quân = tổng tiền ÷ tổng số điện trên hóa đơn điện lực của **kỳ chốt số** (hóa đơn điện lực gắn với kỳ chốt số chứa ngày cuối ghi trên hóa đơn điện lực). Hóa đơn điện lực có ngày đầu và ngày cuối. Kỳ chưa nhập hóa đơn điện lực thì hóa đơn phòng dùng cách này giữ ở trạng thái Nháp.

#### BR-15 (1.1)

Tính theo ngày, áp cho tháng vào ở và tháng trả phòng:
- Số ngày ở = ngày trả phòng − ngày vào ở (tính ngày vào, không tính ngày trả). Ví dụ vào 10, trả 25 cùng tháng thì ở 15 ngày.
- Khoản bật tính theo ngày = đơn giá tháng × số ngày ở trong tháng ÷ số ngày của tháng lịch đó.
- Lưu ý: code hiện tại đang tính cả ngày trả phòng. Code sẽ sửa theo quy tắc này ở hạng mục 4.

#### BR-16

Giữ xe theo loại: phí giữ xe = Σ (số xe từng loại × giá loại xe).

#### BR-17 (1.1)

Đổi giá phòng, giá điện nước, phí: có hiệu lực từ tháng sau. Hóa đơn đã lập giữ nguyên giá cũ.

Mỗi lần đổi, app ghi lại ai đổi, đổi gì, lúc nào, và báo cho chủ hộ cùng người nhà. Giá đền đồ đạc theo quy tắc riêng (BR-32).

#### BR-18 (1.1)

Làm tròn: hộ chọn một trong ba cách: không làm tròn, làm tròn tổng đến 1.000đ, làm tròn từng dòng đến 1.000đ. Cách làm tròn là **nửa lên** (≥ 500đ lên, < 500đ xuống).

#### BR-19

Thêm, bớt, đổi tên phòng hoặc đổi đồng hồ không làm thay đổi hóa đơn đã lập.

#### BR-20 (1.1)

Mỗi hộ tự cài 2 điều kiện hoàn cọc: **số ngày phải báo trước** và **thời gian ở tối thiểu** (nhà mẫu: 30 ngày và 6 tháng).
- Thời gian ở tính theo tháng lịch, từ ngày vào ở đến ngày trả phòng.
- Số ngày báo trước = ngày trả phòng − ngày báo.
- **Ở chưa đủ thời gian tối thiểu:** **mất toàn bộ cọc**, không áp các mức phạt ở BR-24. Nợ kỳ cuối, đền đồ đạc, phí vệ sinh **không trừ vào cọc**; người thuê trả riêng toàn bộ.
  - Ví dụ P9 ở 4 tháng: cọc 2.200.000đ mất hết. Nợ 275.000đ + phí vệ sinh 150.000đ thì người thuê trả thêm 425.000đ.
  - Cách tính này giống trường hợp phạt 100% ở BR-24.
  - Tiền phòng trả trước cho những ngày chưa ở: **chủ nhà quyết định** hoàn hoặc không (BR-26).
- **Ở đủ thời gian và báo đủ ngày:** không phạt cọc.
- **Ở đủ thời gian nhưng báo trễ hoặc không báo:** áp BR-24.

#### BR-21 (1.1)

Phần chênh lệch điện = tiền hóa đơn điện lực − tổng tiền điện thu của các phòng. App luôn hiển thị cho chủ nhà khi đã nhập hóa đơn điện lực.

Hộ chọn một trong hai cách xử lý:
- chủ nhà chịu (mặc định);
- chia thêm cho các phòng theo số điện.

Khi chia thêm, app kiểm tra lại đơn giá điện thực thu của từng phòng. Vượt mức trần (BR-09) thì chặn và báo.

#### BR-22 (1.1)

Mọi quyết định khác đề xuất của app khi tất toán đều bắt buộc ghi lý do, và app ghi vào nhật ký. Các quyết định đó gồm: chọn mức phạt 50%/20%, đổi cách hoàn tiền trả trước cho riêng một lượt, bỏ một khoản đền.

#### BR-23 (1.1)

Quản trị hệ thống dùng **tài khoản riêng**, tách khỏi tài khoản người nhà. Quản trị chỉ xem thông tin hộ, chủ hộ, gói, số phòng và tiền gói. Quản trị không xem hóa đơn, người thuê, sổ thu chi, không đặt hay sửa giá của nhà nào. Mọi thao tác quản trị bắt buộc ghi lý do và lưu nhật ký.

#### BR-24 (1.1, mới) – Phạt cọc 3 mức

Áp khi người thuê ở đủ thời gian tối thiểu nhưng báo trễ hoặc không báo.
- **Báo trễ hoặc không báo, không có lý do:** app đề xuất phạt **100%** cọc.
- **Có lý do chính đáng:** chủ nhà chọn **50%** hoặc **20%**, bắt buộc ghi lý do.

Ví dụ: cọc 2.800.000đ, nợ kỳ cuối 422.000đ (chưa tính đền, phí vệ sinh):
- phạt 100% → hoàn 0đ, người thuê trả thêm 422.000đ;
- phạt 50% → hoàn 978.000đ;
- phạt 20% → hoàn 1.818.000đ.

#### BR-25 (1.1, mới) – Kết quả tất toán âm

Số hoàn âm thì phần âm thành **khoản người thuê còn nợ**. Khoản này hiện trên bản tất toán và trên hóa đơn cuối, thu như một hóa đơn thường.

#### BR-26 (1.1, mới) – Hoàn tiền phòng trả trước

Hộ cài đặt một lần: **hoàn theo số ngày còn lại** hoặc **không hoàn**. Khi trả phòng, chủ nhà đổi được cho riêng lượt đó, kèm ghi chú (BR-22). Quy tắc này áp cả cho người ở chưa đủ thời gian tối thiểu: mất cọc không đồng nghĩa mất tiền phòng trả trước.

Bản tất toán ghi rõ dòng hoàn (ví dụ: trả trước tháng 3, trả phòng 20/3 → hoàn 2.000.000 × 12 ÷ 31 = 774.194đ) hoặc ghi "không hoàn".

#### BR-27 (1.1, mới) – Ngày chốt

Ngày chốt chỉ dùng để đọc số điện nước; tiền phòng không phụ thuộc ngày chốt (BR-11).
- Thiết lập nhà không hỏi ngày chốt. Ở lần chốt số đầu tiên, chủ hộ ghi ngày chốt, và ngày đó thành ngày chốt hằng tháng.
- Đổi ngày chốt có hiệu lực từ lần chốt sau.
- Người mới vào ở thì điện nước tính từ chỉ số lúc nhận phòng (BR-37) đến lần chốt của tháng sau tháng vào ở (mục 5.6).

#### BR-28 (1.1, mới) – Sổ thu chi

- Sổ có hai phần, **Thu** và **Chi**:
  - khoản thu ghi ai gửi, bao nhiêu (ví dụ lương người nhà gửi về);
  - khoản chi ghi mua gì, bao nhiêu, thuộc nhóm nào.
- 22:00 mỗi ngày app tự tổng kết ngày.
- Khoản đã ghi sửa được trong 3 ngày, sau đó khóa. Mọi lần sửa đều được ghi lại.
- Sổ thu chi không nhận tiền phòng (BR-12 đã bỏ).

#### BR-29 (1.1, mới) – Sổ riêng từng người

Mỗi tài khoản có một sổ thu chi riêng. Sổ gắn với người, không gắn với hộ. Chủ hộ, người nhà và người thuê không xem được sổ của nhau.

#### BR-30 (1.1, mới) – Gửi hóa đơn

Mọi gói đều gửi hóa đơn bằng **đường dẫn xem riêng** kèm ảnh và mã VietQR, qua nút "Gửi qua Zalo".
- Người thuê không cần đăng nhập để xem.
- Đường dẫn dài, khó đoán, và hết hiệu lực khi hóa đơn bị hủy.

#### BR-31 (1.1, mới) – Kiểm đồ đạc và bản cam kết bàn giao

**Lúc nhận phòng:**
- Hai bên cùng kiểm từng món, chụp ảnh. Lỗi có sẵn thì ghi rõ.
- Hai bên ký bản cam kết.
- Ký xong, app khóa bản cam kết; không ai sửa được.

**Bản cam kết gồm 3 điều:**
1. Đồ đạc đúng như danh sách và ảnh, ở tình trạng tốt, trừ lỗi đã ghi.
2. Khi trả phòng, đồ hư hỏng hoặc mất thì người thuê sửa hoặc đền theo giá trong danh sách, trừ vào cọc.
3. Lỗi có sẵn và hao mòn do dùng bình thường thì không phải đền.

**Lúc trả phòng:**
- Đối chiếu ảnh trước/sau. Mỗi món chọn Như cũ / Hư hỏng (phí sửa) / Mất (tiền đền).
- Phải có người kiểm phía chủ nhà và người thuê xác nhận thì mới xác nhận trả phòng.

#### BR-32 (1.1, mới) – Giá đền đồ đạc

Chủ hộ tự đặt cho từng món: giá mua mới, năm mua, hao mòn mỗi năm (%), mức giữ tối thiểu (%), phí sửa khi hư.

**Cách tính:**
- Đền khi hư = phí sửa.
- Đền khi mất = giá mua mới × max(mức giữ tối thiểu, 100% − hao mòn × số năm đã dùng), làm tròn xuống 1.000đ.

**Khóa giá:**
- **Giá đã ký là giá đã khóa:** khi trả phòng, app chỉ dùng giá trong bản cam kết người thuê đã ký. Không ai sửa được giá đó, kể cả giảm.
- **Mỗi năm chỉ đổi giá 1 lần:** chủ hộ lưu thay đổi xong thì cả bảng giá **khóa 365 ngày**.
  - Trang giá hiện **thông báo đỏ đếm ngược** số ngày còn lại và ngày mở lại.
  - Trong thời gian khóa không ai sửa được giá các món đã có, kể cả chủ hộ. Không có chức năng giảm giá riêng.
  - Lần lập bảng giá đầu tiên không tính khóa.
- **Mua đồ mới trong lúc khóa:** được thêm món mới. Giá món mới khóa chung với cả bảng, mở cùng ngày. Đồng hồ 365 ngày không bị tính lại.
- Trước khi mở khóa 7 ngày và đúng ngày mở, app báo cho chủ hộ.

Ví dụ: máy lạnh mua 2024 giá 7.500.000đ, hao mòn 10%/năm, giữ tối thiểu 30%.
- Đến 2026 còn 80% → đền khi mất 6.000.000đ.
- Dùng 9 năm vẫn giữ 30% → 2.250.000đ.

#### BR-33 (1.1, mới) – Quyền sửa giá đền

Chỉ chủ hộ được sửa bảng giá đền. Người nhà và người thuê chỉ xem. Quản trị hệ thống không đặt và không sửa giá.

#### BR-34 (1.1, mới) – Áp giá đền mới cho người đang ở

**Mặc định:** giá mới chỉ áp cho người nhận phòng sau. Người đang ở vẫn được báo.

**Muốn áp cho người đang ở:** chủ hộ gửi đề nghị.
- Người thuê xem bảng giá đã ký và giá mới, rồi chọn **Đồng ý** (xác nhận bằng mã) hoặc **Không đồng ý**.
- **Im lặng không phải là đồng ý:** sau 7 ngày không trả lời thì giữ giá cũ. App nhắc lại người thuê sau 3 ngày.

**Nhật ký thay đổi giá** không xóa được. Nhật ký ghi ai đổi, đổi gì, lúc nào, áp cho ai, ai đã đồng ý. Người thuê xem được nhật ký này.

#### BR-35 (1.1, mới) – Thời hạn ở

Lúc nhận người, thời hạn ở là tùy chọn: "Chưa xác định" (mặc định) hoặc "Có thời hạn" kèm số tháng. Điều kiện hoàn cọc không phụ thuộc thời hạn ở.

#### BR-36 (1.1, mới) – Báo trả phòng

Khi trả phòng, chủ nhà chọn một trong hai:
- **Có báo trước:** nhập ngày báo.
- **Không báo:** coi như báo trễ.

Báo chưa đủ số ngày quy định thì xử lý như không báo. Người thuê cũng báo trả phòng được trên điện thoại của mình; app ghi ngày báo và báo cho chủ hộ.

#### BR-37 (1.1, mới, MVP-2) – Đọc chỉ số từ ảnh

1. Lúc nhận phòng, chủ nhà chụp đồng hồ làm mốc. Mỗi đồng hồ có seri hoặc tem mã phòng.
2. Trước ngày chốt 2 ngày, app nhắc người thuê qua Zalo.
3. Người thuê chụp **trực tiếp trong app**, không chọn ảnh có sẵn. App ghi giờ chụp và so seri đồng hồ.
4. App đọc số và kiểm tra hợp lý: số mới không nhỏ hơn số cũ; mức dùng không vượt gấp đôi trung bình 3 kỳ trước.
5. App chắc chắn từ 90% trở lên và số hợp lý thì tự cập nhật. Không thì chờ chủ nhà duyệt.
6. Quá hạn mà chưa gửi ảnh thì chủ nhà tự chụp hoặc nhập tay.
7. Chủ nhà luôn sửa được số; mọi lần sửa đều được ghi lại.
8. Ảnh lưu ít nhất 12 tháng.

Luôn còn cách nhập tay cả bảng.

#### BR-38 (1.1, mới) – Ghép tiền

**Khi hộ đã kết nối ngân hàng** qua dịch vụ báo biến động số dư:
- Tiền vào có mã chuyển khoản thì app tự ghép với hóa đơn.
- Tiền ghi sai nội dung vào **hàng chờ ghép**, kèm gợi ý theo số tiền hoặc số điện thoại người thuê.
- Chủ nhà bấm ghép vào hóa đơn gợi ý hoặc chọn hóa đơn khác.
- Trả thiếu thì hóa đơn ở Trả một phần.

**Chưa kết nối ngân hàng:** chủ nhà bấm "Ghi nhận tiền" trên từng hóa đơn.

Tiền mặt luôn ghi tay, có ghi người nhận.

#### BR-39 (1.1, mới) – Thông báo

**Mức độ:** mỗi loại thông báo có một mức: Thường, Cần xử lý, Bảo mật, Nhẹ (gộp theo ngày).

**Kênh nhận:**
- Mọi thông báo có trong app (chuông).
- Kênh Zalo, SMS, email do người dùng bật/tắt (MVP-2). SMS chỉ dùng cho tin bảo mật, vì mỗi tin có phí.

**Giờ yên lặng 22:00–7:00:**
- Tin thường gửi gộp lúc 7:00.
- Tin bảo mật gửi ngay.

Danh sách 23 loại thông báo nằm trong SRS mục 3.9.

#### BR-40 (1.1, mới) – Gói dịch vụ

Xem mục 6.

#### BR-41 (1.1, mới) – Lấy lại mật khẩu

- Lấy lại qua số điện thoại hoặc email đã đăng ký: mã 6 số, hiệu lực 5 phút.
  - Nhập sai 5 lần thì khóa 15 phút.
  - Mỗi tài khoản tối đa 5 mã mỗi ngày.
- App luôn báo "đã gửi mã", kể cả khi số hoặc email chưa đăng ký, để người lạ không dò ra tài khoản nào đang có.
- Đổi mật khẩu xong, app đăng xuất mọi máy khác và báo về số điện thoại cùng email.
- Đổi số điện thoại phải xác thực cả số cũ lẫn số mới. Đổi email phải xác thực email mới.
- MVP-1: chủ hộ đặt lại mật khẩu cho người nhà và người thuê.

## 6. Mô hình kinh doanh

### 6.1 Hai gói

| Gói | Dành cho | Gồm có |
| --- | --- | --- |
| Gói 2 – Sổ thu chi | Ai cũng dùng được, không cần có nhà trọ | Sổ thu chi riêng, tự tổng kết 22h, báo cáo tháng, xuất Excel |
| Gói 1 – Nhà trọ + Sổ thu chi | Chủ hộ có phòng cho thuê | Toàn bộ sổ tiền phòng và sổ thu chi. Có 3 mức theo số phòng: Cơ bản (tối đa 5 phòng), Tiện lợi (tối đa 15 phòng, nhiều dãy), Nhà lớn (tối đa 50 phòng) |

Chia theo hóa đơn điện lực, kết nối ngân hàng tự ghép tiền, tự nhắc nợ thuộc mức Tiện lợi trở lên. Người thuê dùng miễn phí. Người nhà dùng chung gói của chủ hộ, mỗi người một sổ thu chi riêng.

### 6.2 Bảng giá (chốt 17/12/2026)

2 tháng đầu miễn phí cho mọi gói. Trả trước 3/6/12 tháng được giảm 10%/15%/25%, làm tròn xuống 1.000đ.

| Gói | 2 tháng đầu | 1 tháng | 3 tháng | 6 tháng | 12 tháng |
| --- | --- | --- | --- | --- | --- |
| Gói 2 – Sổ thu chi | Miễn phí | 19.000đ | 51.000đ | 96.000đ | 171.000đ |
| Gói 1 – Cơ bản (5 phòng) | Miễn phí | 29.000đ | 78.000đ | 147.000đ | 261.000đ |
| Gói 1 – Tiện lợi (15 phòng) | Miễn phí | 39.000đ | 105.000đ | 198.000đ | 351.000đ |
| Gói 1 – Nhà lớn (50 phòng) | Miễn phí | 89.000đ | 240.000đ | 453.000đ | 801.000đ |

### 6.3 Quy tắc gói

1. Người chọn Gói 2 dùng thử Sổ thu chi. Người chọn Gói 1 dùng thử mức Tiện lợi.
2. **Hết thử mà chưa mua:** chỉ xem và xuất Excel. Không ghi mới, không tạo hóa đơn mới. Dữ liệu giữ nguyên.
3. **Vượt số phòng của gói:** chặn tạo phòng mới, hiện nút nâng gói. Phòng cũ và dữ liệu giữ nguyên.
4. **Nâng gói giữa chừng:** số ngày còn lại của gói cũ quy ra tiền, trừ vào giá gói mới.
   - Ví dụ: Cơ bản 1 tháng còn 20/30 ngày → 19.333đ, làm tròn xuống 19.000đ.
   - Nâng lên Tiện lợi trả 39.000 − 19.000 = 20.000đ.
5. Người dùng Gói 2 nâng lên Gói 1 trong app; sổ thu chi cũ giữ nguyên.
6. Mỗi số điện thoại chỉ dùng thử một lần.
7. Thanh toán gói bằng VietQR có nội dung riêng của từng tài khoản. Trả tiền mặt thì quản trị kích hoạt tay, kèm lý do (MVP-2).
8. Trước khi thu tiền gói của hộ khác, chủ dự án tìm hiểu thủ tục đăng ký kinh doanh và thuế cho việc bán phần mềm.

### 6.4 Chi phí vận hành (ước tính)

- **Giai đoạn thử:** dùng gói miễn phí của dịch vụ đám mây.
- **Khi có khách trả phí:** chuyển sang VPS khoảng 100–200 nghìn đồng/tháng.
- **Chi phí theo lượt dùng:** SMS mã xác thực, đọc số từ ảnh, dịch vụ báo biến động số dư. Các khoản này cần tính vào giá gói trước khi mở MVP-2.

### 6.5 Trang quản trị (MVP-2)

Trang quản trị gồm:
- tổng quan số hộ theo trạng thái;
- danh sách hộ;
- kích hoạt và gia hạn tay;
- đối soát tiền gói;
- hỗ trợ tài khoản;
- bảng giá gói;
- nhật ký quản trị.

Quản trị dùng tài khoản riêng và không thấy dữ liệu nhà trọ hay sổ thu chi của bất kỳ ai (BR-23).

## 7. Giả định, ràng buộc, rủi ro

**Giả định**

- Chủ nhà và người thuê có điện thoại thông minh, có Internet, có Zalo.
- MVP-1 nhập chỉ số bằng tay. Đọc số từ ảnh làm ở MVP-2.
- Chủ nhà nhận được hóa đơn điện lực hằng tháng.

**Ràng buộc**

- Phát hành dạng Web App (PWA).
- Giai đoạn hiện tại làm và kiểm chuẩn trên máy tính (Chrome, Edge; 1440px và 1280px). Điện thoại kiểm sau.
- Ngân sách giai đoạn thử gần 0đ; một người phát triển.

**Rủi ro**

| Rủi ro | Mức độ | Cách giảm |
| --- | --- | --- |
| Người lớn tuổi thấy khó dùng | Cao | Trang chủ "Việc của kỳ", chữ to, ít bước; người làm app cài giúp lần đầu |
| Mất dữ liệu | Cao | Sao lưu tự động hằng ngày ra nơi lưu trữ khác máy chủ; thử khôi phục mỗi tháng; cho xuất Excel bất cứ lúc nào |
| Lộ dữ liệu người thuê | Cao | Kiểm tra quyền ở máy chủ cho mọi yêu cầu; đường dẫn hóa đơn khó đoán; tách tài khoản quản trị |
| Tranh chấp khi trả phòng | Cao | Ảnh đồ đạc lúc nhận, bản cam kết có chữ ký, giá đền khóa 365 ngày, nhật ký không xóa được |
| Thu tiền điện sai quy định | Trung bình | Cảnh báo đơn giá, kiểm trần khi chia chênh lệch |
| App đọc sai số từ ảnh | Trung bình | Ngưỡng 90%, kiểm tra hợp lý, chủ nhà duyệt khi nghi ngờ, luôn nhập tay được |
| Chi phí SMS, OCR, ngân hàng tăng theo số hộ | Trung bình | Chỉ gửi SMS cho tin bảo mật; tính chi phí vào giá gói trước MVP-2 |
| Khách không trả phí sau dùng thử | Trung bình | Dùng thử 2 tháng trùng kỳ thu tiền; bảng giá rẻ hơn thị trường |
