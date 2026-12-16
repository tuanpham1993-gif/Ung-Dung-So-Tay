# SRS – Ứng dụng Sổ tay tài chính gia đình

Dec 13, 2026 · @TuanPham

Đặc tả yêu cầu phần mềm cho phiên bản 1.0. Quy tắc nghiệp vụ (mã BR-xx), quy trình và mô hình kinh doanh nằm trong tài liệu BA: Doc.

**Cập nhật 14/12/2026:** thiết lập nhà theo khung chung cho mọi hộ (3.2), đồng hồ riêng/chung, tính tiền theo ngày, giá giữ xe theo loại xe, chia tiền điện theo hóa đơn điện lực; cập nhật dữ liệu (mục 5) và tiêu chí nghiệm thu (mục 7).

## 1. Giới thiệu

Tài liệu mô tả yêu cầu của phiên bản 1.0 để thiết kế, lập trình và kiểm thử. Phạm vi gồm hai phân hệ (Sổ tiền phòng trọ, Sổ chi tiêu gia đình) cùng tài khoản, phân quyền, gói và thanh toán gói.

**Thuật ngữ**

| Thuật ngữ | Nghĩa |
| --- | --- |
| Hộ (household) | Một gia đình dùng app, có nhà, phòng và sổ chi tiêu riêng |
| Phòng | Đơn vị cho thuê hoặc phòng người nhà thuộc một lầu |
| Lượt thuê (tenancy) | Một người hoặc hộ thuê ở một phòng, từ ngày vào đến ngày ra |
| Kỳ | Một tháng tính tiền |
| Chỉ số | Số trên đồng hồ điện hoặc nước tại ngày chốt |
| Đồng hồ (meter) | Đồng hồ điện hoặc nước; riêng một phòng hoặc chung nhiều phòng |
| Đơn giá bình quân | Tổng tiền ÷ tổng số điện trên hóa đơn điện lực của kỳ |
| Tính theo ngày | Tính khoản phí theo số ngày ở thực tế khi vào hoặc ra giữa kỳ |
| Loại xe | Danh mục xe (tay ga, xe số, xe đạp…) do hộ tự đặt kèm giá giữ xe |
| Hóa đơn | Tổng tiền một phòng phải trả trong một kỳ, gồm nhiều dòng phí |
| Gói | Mức dịch vụ của hộ: Miễn phí, Tiện lợi, Nhà lớn |
| PWA | Web App cài lên màn hình chính như app thật |
| VietQR | Mã QR chuyển khoản chuẩn chung của ngân hàng Việt Nam |
| Webhook | Thông báo tự động từ cổng đối soát gửi về máy chủ khi có tiền về |
| BR-xx | Mã quy tắc nghiệp vụ, định nghĩa trong tài liệu BA |

## 2. Tổng quan hệ thống

Hệ thống là một Web App dùng chung cho mọi hộ và mọi vai trò; giao diện đổi theo vai trò, còn quyền truy cập do máy chủ quyết định.

![kiến trúc hệ thống · 7 thành phần](images/SRS-kien-truc.png)

kiến trúc hệ thống · 7 thành phần

Cổng đối soát gửi webhook mỗi khi có tiền về tài khoản nhận; máy chủ khớp với hóa đơn hoặc gói theo nội dung chuyển khoản.

| Thành phần | Công nghệ đề xuất |
| --- | --- |
| Giao diện | PWA bằng Next.js (React) hoặc Flutter Web |
| Máy chủ | Python FastAPI, Pydantic, SQLAlchemy, Alembic |
| Cơ sở dữ liệu | PostgreSQL |
| Thanh toán | VietQR; cổng đối soát như SePay hoặc Casso |
| Triển khai | Docker; giai đoạn thử dùng gói miễn phí của dịch vụ đám mây, sau đó VPS |

## 3. Yêu cầu chức năng

Mức ưu tiên: **Phải có** = có trong bản MVP; **Nên có** = ngay sau MVP; **Để sau** = giai đoạn 2.

### 3.1 Tài khoản và xác thực (AUTH)

| Mã | Yêu cầu | Ưu tiên |
| --- | --- | --- |
| FR-AUTH-01 | Chủ nhà đăng ký hộ bằng số điện thoại hoặc email và mật khẩu | Phải có |
| FR-AUTH-02 | Đăng nhập, đăng xuất, nhớ đăng nhập trên thiết bị | Phải có |
| FR-AUTH-03 | Chủ nhà cấp tài khoản cho người nhà và cho từng phòng (tên đăng nhập + mật khẩu tạm) | Phải có |
| FR-AUTH-04 | Bắt đổi mật khẩu ở lần đăng nhập đầu; chủ nhà đặt lại mật khẩu cho phòng | Phải có |
| FR-AUTH-05 | Khóa tài khoản người thuê khi trả phòng, giữ lại lịch sử hóa đơn | Phải có |

### 3.2 Thiết lập nhà (SET)

| Mã | Yêu cầu | Ưu tiên |
| --- | --- | --- |
| FR-SET-01 | Trình thiết lập 5 bước: (1) kiểu nhà; (2) cấu trúc – nhập số dãy, số lầu, số phòng mỗi lầu, app tự sinh phòng, sửa tên được; (3) bảng phí và loại xe từ mẫu có sẵn; (4) đồng hồ điện nước; (5) chu kỳ thu tiền. Kết thúc bằng xem trước một hóa đơn mẫu | Phải có |
| FR-SET-02 | Cấu trúc nhà linh hoạt: dãy và lầu là cấp tùy chọn; thêm, bớt, đổi tên, sắp xếp phòng bất kỳ lúc nào mà không ảnh hưởng hóa đơn đã lập (BR-19) | Phải có |
| FR-SET-03 | Khai báo khoản phí với cách tính: theo chỉ số, chia theo hóa đơn điện lực, theo người, theo phòng, theo xe, khoán, một lần; mỗi khoản có cờ tính theo ngày | Phải có |
| FR-SET-04 | Đặt giá theo 3 cấp: chung của hộ, theo dãy/lầu, riêng từng phòng (BR-02); áp dụng hàng loạt và sao chép cài đặt sang các phòng khác | Phải có |
| FR-SET-05 | Khai báo đồng hồ: riêng một phòng, chung nhiều phòng (chia đều, theo người, theo tỉ lệ) hoặc không có đồng hồ (BR-13) | Phải có |
| FR-SET-06 | Danh mục loại xe và giá giữ xe của từng loại do hộ tự đặt (BR-16) | Phải có |
| FR-SET-07 | Cài đặt chu kỳ: ngày chốt số, hạn đóng, ngày nhắc, ngày nhắc nhập hóa đơn điện lực, kiểu thu (trả trước/trả sau), tính theo ngày, làm tròn; điều kiện hoàn cọc: số ngày báo trước và thời gian ở tối thiểu (BR-11, BR-15, BR-18, BR-20) | Phải có |
| FR-SET-08 | Đổi giá có hiệu lực từ một kỳ chọn trước, lưu lịch sử giá (BR-17) | Phải có |
| FR-SET-09 | Đánh dấu loại phòng: cho thuê, người nhà, trống, ngưng sử dụng | Phải có |
| FR-SET-10 | Nhập danh sách phòng từ file Excel | Để sau |

### 3.3 Sổ tiền phòng (ROOM)

| Mã | Yêu cầu | Ưu tiên |
| --- | --- | --- |
| FR-ROOM-01 | Danh sách phòng theo lầu, hiện trạng thái thu tiền của kỳ và tổng đã thu/phải thu | Phải có |
| FR-ROOM-02 | Quản lý người thuê: tên, số điện thoại, số người, danh sách xe theo loại (biển số tùy chọn), ngày vào ở, tiền cọc | Phải có |
| FR-ROOM-03 | Nhập chỉ số điện nước theo kỳ cho từng đồng hồ (riêng hoặc chung), kiểm tra theo BR-01 | Phải có |
| FR-ROOM-04 | Tự tạo hóa đơn cho mọi phòng cho thuê của kỳ, tính theo ngày cho lượt thuê vào hoặc ra giữa kỳ (BR-15), xem trước rồi gửi | Phải có |
| FR-ROOM-05 | Hóa đơn có mã VietQR kèm đúng số tiền và nội dung chuyển khoản | Phải có |
| FR-ROOM-06 | Ghi nhận thanh toán tiền mặt bằng một nút "Đã thu" | Phải có |
| FR-ROOM-07 | Tự khớp chuyển khoản với hóa đơn qua webhook (BR-05) | Phải có (gói Tiện lợi) |
| FR-ROOM-08 | Nhắc phòng chưa đóng bằng thông báo trong app | Phải có |
| FR-ROOM-09 | Trả phòng: ghi ngày báo trả phòng; tạo hóa đơn cuối kỳ (tiền phòng tính đến ngày trả phòng); kiểm tra điều kiện hoàn cọc (BR-20); đủ điều kiện thì trừ nợ, khấu trừ rồi hoàn cọc (BR-06), không đủ thì không hoàn cọc và thu riêng hóa đơn cuối kỳ; chủ nhà được du di kèm ghi chú bắt buộc (BR-22) | Nên có |
| FR-ROOM-10 | Hợp đồng: lưu ngày bắt đầu, ảnh hợp đồng, nhắc xem giá sau 12 tháng (BR-07) | Nên có |
| FR-ROOM-11 | Chia tiền điện theo hóa đơn điện lực: nhập tổng tiền và tổng số điện của kỳ, app tính đơn giá bình quân (BR-14) và hiển thị phần chênh lệch (BR-21); đơn giá cố định là lựa chọn phụ kèm cảnh báo (BR-09) | Phải có (gói Tiện lợi) |
| FR-ROOM-12 | Báo sự cố từ người thuê; thông báo chung cho cả nhà trọ | Để sau |
| FR-ROOM-13 | Chụp ảnh đồng hồ, AI đọc chỉ số | Để sau |

### 3.4 Sổ chi tiêu (EXP)

| Mã | Yêu cầu | Ưu tiên |
| --- | --- | --- |
| FR-EXP-01 | Ghi khoản thu, chi: số tiền, nhóm, ngày, ghi chú, người ghi | Phải có |
| FR-EXP-02 | Tiền phòng đã thu tự vào khoản thu của sổ hộ chủ nhà (BR-12) | Phải có |
| FR-EXP-03 | Tổng quan tháng: tổng thu, tổng chi, còn dư, chi theo nhóm | Phải có |
| FR-EXP-04 | Nhóm chi tự đặt; khoản chi định kỳ (học phí, internet) | Nên có |
| FR-EXP-05 | Ngân sách tháng, quỹ tiết kiệm | Để sau |
| FR-EXP-06 | Ghi chi tiêu bằng giọng nói | Để sau |

### 3.5 Phía người thuê (TEN)

| Mã | Yêu cầu | Ưu tiên |
| --- | --- | --- |
| FR-TEN-01 | Trang chủ người thuê chỉ có 2 mục: sổ chi tiêu riêng, phòng của mình | Phải có |
| FR-TEN-02 | Xem hóa đơn chi tiết (chỉ số cũ, mới, từng khoản, số ngày tính nếu ở không đủ tháng), quét QR để trả | Phải có |
| FR-TEN-03 | Báo cáo hằng tháng: lịch sử hóa đơn, trạng thái, tải PDF cả năm | Nên có |
| FR-TEN-04 | Xem tiền cọc và thông tin hợp đồng của phòng mình | Nên có |

### 3.6 Gói và thanh toán gói (SUB)

| Mã | Yêu cầu | Ưu tiên |
| --- | --- | --- |
| FR-SUB-01 | Tạo hộ mới được dùng thử 1 tháng đầy đủ gói Tiện lợi | Phải có |
| FR-SUB-02 | Hiện số ngày dùng thử còn lại; nhắc khi còn 10 ngày, 3 ngày và ngày cuối | Phải có |
| FR-SUB-03 | Chọn gói 1/3/6/12 tháng, thanh toán VietQR, tự kích hoạt qua webhook | Phải có |
| FR-SUB-04 | Hết hạn: 7 ngày ân hạn, về gói Miễn phí, khóa tính năng trả phí, giữ dữ liệu | Phải có |
| FR-SUB-05 | Trang quản trị gói: xem mục 3.8 | Phải có |

### 3.7 Báo cáo và sao lưu (REP)

| Mã | Yêu cầu | Ưu tiên |
| --- | --- | --- |
| FR-REP-01 | Xuất Excel toàn bộ dữ liệu của hộ (phòng, hóa đơn, thanh toán, thu chi) | Phải có |
| FR-REP-02 | Báo cáo năm: thu nhập cho thuê, chi phí sửa chữa | Nên có |

### 3.8 Trang quản trị hệ thống (ADM)

| Mã | Yêu cầu | Ưu tiên |
| --- | --- | --- |
| FR-ADM-01 | Chỉ tài khoản có quyền quản trị hệ thống vào được trang quản trị; tách khỏi quyền trong hộ | Phải có |
| FR-ADM-02 | Tổng quan: số hộ theo trạng thái (dùng thử, trả phí, ân hạn, miễn phí), doanh thu gói trong tháng, danh sách hộ sắp hết hạn trong 7 ngày | Phải có |
| FR-ADM-03 | Danh sách hộ: tìm theo tên hộ hoặc số điện thoại chủ nhà, lọc theo gói và trạng thái; chi tiết hộ gồm chủ nhà, gói, ngày hết hạn, số phòng, lịch sử trả tiền gói (BR-23) | Phải có |
| FR-ADM-04 | Kích hoạt hoặc gia hạn gói bằng tay (chọn gói, thời hạn, số tiền đã nhận), bắt buộc ghi lý do | Phải có |
| FR-ADM-05 | Đối soát tiền gói: danh sách giao dịch vào tài khoản của app, trạng thái khớp; khớp tay giao dịch chưa khớp với một hộ | Phải có |
| FR-ADM-06 | Nhật ký quản trị: xem và lọc mọi thao tác của quản trị (người làm, thời điểm, hộ, lý do) | Phải có |
| FR-ADM-07 | Hỗ trợ tài khoản: đặt lại mật khẩu chủ nhà (mật khẩu tạm, bắt đổi), khóa và mở khóa tài khoản khi vi phạm | Nên có |
| FR-ADM-08 | Bảng giá gói: sửa giá, thời hạn, giới hạn phòng, số ngày dùng thử và ân hạn; giá mới chỉ áp cho lần mua sau | Nên có |
| FR-ADM-09 | Doanh thu theo tháng và theo gói, xuất Excel | Nên có |
| FR-ADM-10 | Gửi thông báo hệ thống tới mọi chủ nhà (bảo trì, cập nhật) | Để sau |

## 4. Phân quyền

Mọi yêu cầu đến API đều được kiểm tra quyền ở máy chủ, không chỉ ẩn nút trên giao diện.

| Chức năng | Chủ nhà | Người nhà | Người thuê | Quản trị hệ thống |
| --- | --- | --- | --- | --- |
| Thiết lập nhà, bảng phí | Có | Khi được cấp quyền sửa | Không | Không |
| Nhập chỉ số, tạo và gửi hóa đơn | Có | Khi được cấp quyền sửa | Không | Không |
| Xem tất cả phòng | Có | Có | Không | Không |
| Xem hóa đơn, cọc, hợp đồng của phòng mình | Có | Có | Có (chỉ phòng mình) | Không |
| Ghi nhận thanh toán tiền mặt | Có | Khi được cấp quyền sửa | Không | Không |
| Sổ chi tiêu của hộ chủ nhà | Có | Có | Không | Không |
| Sổ chi tiêu riêng của người thuê | Không | Không | Chỉ chủ sổ | Không |
| Cấp, khóa, đặt lại mật khẩu tài khoản phòng | Có | Không | Không | Chỉ khóa khi vi phạm |
| Mua, gia hạn gói | Có | Không | Không | Kích hoạt tay |
| Trang quản trị: danh sách hộ, gói, doanh thu, đối soát tiền gói | Không | Không | Không | Có |
| Đặt lại mật khẩu chủ nhà | Không | Không | Không | Có (ghi lý do) |

**Quy tắc kỹ thuật**

- Mọi bản ghi nghiệp vụ gắn `household_id`; truy vấn luôn lọc theo hộ của người gọi.
- Tài khoản người thuê gắn với một lượt thuê đang hiệu lực; chỉ truy vấn theo `room_id` của lượt thuê đó.
- Sổ chi tiêu gắn chủ sở hữu; quyền xem sổ không suy ra từ quyền chủ nhà.

## 5. Yêu cầu dữ liệu

Dữ liệu tách theo hộ (multi-tenant); tiền lưu bằng số nguyên đồng (BIGINT), không dùng số thực.

| Thực thể | Trường chính | Ghi chú |
| --- | --- | --- |
| households | tên, ngày chốt số, hạn đóng, ngày nhắc, kiểu thu, làm tròn, số ngày báo trước và thời gian ở tối thiểu để hoàn cọc, cách xử lý chênh lệch điện, tài khoản nhận tiền | Một gia đình dùng app |
| users | tên đăng nhập, số điện thoại, mật khẩu đã băm, trạng thái, cờ quản trị hệ thống | Một người có thể thuộc nhiều hộ |
| memberships | user, household, vai trò, quyền sửa | Chủ nhà, người nhà |
| buildings, floors | tên dãy/khu, tên lầu, thứ tự | Cấu trúc nhà; cả hai cấp đều tùy chọn |
| rooms | mã phòng, dãy/lầu (có thể trống), loại (cho thuê / người nhà / trống / ngưng sử dụng), giá phòng, thứ tự |  |
| tenancies | phòng, tài khoản người thuê, tên hiển thị, số người, ngày vào, ngày báo trả phòng, ngày ra, tiền cọc, kết quả hoàn cọc (hoàn/không hoàn, số tiền, có du di không, ghi chú du di), ảnh hợp đồng | Mỗi lượt thuê một bản ghi |
| vehicle_types | hộ, tên loại xe, giá giữ xe/tháng | Danh mục loại xe (BR-16) |
| tenancy_vehicles | lượt thuê, loại xe, biển số (tùy chọn), ngày bắt đầu, ngày kết thúc | Xe của người thuê |
| fee_templates | tên khoản, cách tính, đơn giá, phạm vi áp dụng (hộ/dãy/lầu), tính theo ngày | Bảng phí chung của hộ |
| room_fees | phòng, khoản phí, đơn giá riêng, bật/tắt | Ghi đè giá chung (BR-02) |
| fee_price_history | khoản phí hoặc giá riêng phòng, đơn giá, áp dụng từ kỳ | Lịch sử giá (BR-17) |
| billing_periods | tháng, năm, trạng thái kỳ |  |
| meters | hộ, loại (điện/nước), kiểu (riêng/chung), cách chia (đều/theo người/tỉ lệ), cách tính giá (cố định/hóa đơn điện lực) | Đồng hồ là đối tượng riêng |
| meter_rooms | đồng hồ, phòng, tỉ lệ | Phòng nào dùng đồng hồ nào |
| utility_bills | hộ, kỳ, tổng tiền, tổng số điện, phần chênh lệch, ảnh hóa đơn | Hóa đơn điện lực, tính đơn giá bình quân (BR-14) |
| meter_readings | đồng hồ, kỳ, chỉ số cũ, chỉ số mới, lý do và chỉ số đầu nếu thay đồng hồ |  |
| invoices | phòng, lượt thuê, kỳ, tổng tiền, đã trả, trạng thái, hạn đóng, mã nội dung chuyển khoản |  |
| invoice_lines | hóa đơn, tên khoản, số lượng, đơn giá, số ngày tính, thành tiền | Lưu ảnh chụp giá tại thời điểm lập |
| payments | hóa đơn, số tiền, hình thức (tiền mặt/chuyển khoản), thời điểm, người xác nhận |  |
| bank_transactions | mã giao dịch, số tiền, nội dung, trạng thái khớp | Dữ liệu từ webhook, chống trùng |
| expense_books | chủ sở hữu (hộ hoặc người thuê), tên sổ |  |
| transactions, categories | sổ, loại thu/chi, số tiền, nhóm, ngày, ghi chú, nguồn (nhập tay / từ tiền phòng) |  |
| subscriptions, subscription_payments | hộ, gói, bắt đầu, hết hạn, dùng thử, số tiền, mã thanh toán |  |
| plans | tên gói, thời hạn, giá, giới hạn phòng, danh sách tính năng, ngày áp dụng | Bảng giá gói do quản trị sửa (FR-ADM-08) |
| notifications | người nhận, loại, nội dung, đã đọc |  |
| audit_logs | ai, làm gì, bản ghi nào, giá trị trước/sau, thời điểm | Cho hóa đơn, thanh toán, phân quyền |

## 6. Yêu cầu phi chức năng

| Mã | Nhóm | Yêu cầu |
| --- | --- | --- |
| NFR-01 | Hiệu năng | Trang mở dưới 2 giây trên mạng 4G; tạo hóa đơn cho 10 phòng dưới 3 giây |
| NFR-02 | Tương thích | Chạy trên Chrome (Android) và Safari (iPhone); cài được lên màn hình chính dạng PWA |
| NFR-03 | Dễ dùng | Tiếng Việt; chữ thân tối thiểu 16px, nút cao tối thiểu 44px; việc chính xong trong tối đa 3 thao tác |
| NFR-04 | Bảo mật | HTTPS; mật khẩu băm bằng bcrypt hoặc Argon2; token có hạn; khóa tạm sau 5 lần đăng nhập sai; xác thực chữ ký webhook |
| NFR-05 | Riêng tư | Có điều khoản sử dụng và chính sách bảo mật; tuân thủ quy định bảo vệ dữ liệu cá nhân hiện hành; chỉ thu thông tin cần thiết của người thuê |
| NFR-06 | Sao lưu | Sao lưu tự động hằng ngày, giữ 30 bản; khôi phục trong tối đa 4 giờ |
| NFR-07 | Ghi vết | Mọi thay đổi hóa đơn, thanh toán, phân quyền được ghi vào audit log |
| NFR-08 | Đúng số liệu | Tiền tính bằng số nguyên đồng; kiểm thử tự động cho toàn bộ công thức hóa đơn, gồm tính theo ngày, đồng hồ chung, chia theo hóa đơn điện lực, giá xe theo loại |
| NFR-09 | Bảo trì | FastAPI theo Router → Service → Repository → Model; migration bằng Alembic; chạy bằng Docker |
| NFR-10 | Mở rộng | Một VPS nhỏ phục vụ tối thiểu 500 hộ; thêm hộ mới hoặc nhà có cấu trúc khác không cần sửa code; không ghi cứng giá trị của bất kỳ nhà nào |

## 7. Phạm vi MVP, tiêu chí nghiệm thu, câu hỏi mở

**Bản MVP** gồm mọi yêu cầu "Phải có" ở mục 3: AUTH-01 đến 05, SET-01 đến 09, ROOM-01 đến 08 và ROOM-11, EXP-01 đến 03, TEN-01 và 02, SUB-01 đến 04, ADM-01 đến 06, REP-01.

**Tiêu chí nghiệm thu (kiểm trên dữ liệu nhà mẫu)**

- ☐ Tạo hộ 4 lầu, 10 phòng (8 cho thuê, P8 và P10 là người nhà) trong tối đa 15 phút
- ☐ Hóa đơn mẫu của P3 (92 số điện theo đơn giá cố định, 5 khối nước, 2 xe máy) ra đúng 3.692.000đ
- ☐ Phòng người nhà không sinh hóa đơn
- ☐ Tài khoản p1.long chỉ xem được Phòng 1; gọi API sang phòng khác bị từ chối
- ☐ Chuyển khoản đúng nội dung và số tiền thì hóa đơn chuyển "Đã thanh toán" trong 1 phút
- ☐ Tiền phòng đã thu xuất hiện trong sổ chi tiêu của hộ
- ☐ Hết dùng thử thì về gói Miễn phí, dữ liệu còn nguyên
- ☐ Xuất Excel đủ phòng, hóa đơn, thanh toán, thu chi
- ☐ Thiết lập được một nhà khác hẳn nhà mẫu (dãy trọ 1 tầng, 12 phòng, không đồng hồ nước, nước 100.000đ/người) mà không sửa code
- ☐ Người thuê vào ở ngày 16 của tháng có 31 ngày, tiền phòng 2.000.000đ: tiền phòng kỳ đầu ra 1.032.258đ (không làm tròn)
- ☐ Hóa đơn điện lực 1.000.000đ cho 400 số: đơn giá bình quân 2.500đ; phòng dùng 92 số ra 230.000đ
- ☐ Phòng có 1 xe tay ga và 1 xe số tính đúng theo giá từng loại do hộ đặt
- ☐ Đổi giá từ kỳ sau thì hóa đơn kỳ trước không đổi
- ☐ Ở 8 tháng, báo trước 30 ngày, cọc 2.800.000đ, hóa đơn cuối kỳ còn nợ 422.000đ: app đề xuất hoàn 2.378.000đ
- ☐ Ở 8 tháng nhưng báo trước 10 ngày: app đề xuất không hoàn cọc, hóa đơn cuối kỳ thu riêng
- ☐ Ở 8 tháng, báo trước 15 ngày: app đề xuất không hoàn cọc; chủ nhà chọn du di thì phải nhập ghi chú, cọc được hoàn và audit log ghi lại
- ☐ Ở 4 tháng dù báo trước đủ 30 ngày: không hoàn cọc; hóa đơn cuối gồm điện nước theo chỉ số và tiền phòng tính đến ngày trả phòng
- ☐ Người thuê vào ở ngày 10, trả phòng ngày 25 của cùng tháng: số ngày ở là 15
- ☐ Hóa đơn điện lực 1.000.000đ, tổng tiền điện thu từ các phòng 900.000đ: app hiển thị chênh lệch 100.000đ
- ☐ Quản trị kích hoạt tay gói Tiện lợi 3 tháng cho một hộ: ngày hết hạn đúng, nhật ký ghi người làm và lý do
- ☐ Quản trị mở chi tiết một hộ: không thấy sổ chi tiêu, hóa đơn tiền phòng, thông tin người thuê; gọi API các phần đó bị từ chối
- ☐ Tài khoản chủ nhà gọi API trang quản trị bị từ chối

**Câu hỏi mở**

- Ngày chốt số điện nước và hạn đóng tiền là ngày nào?<br>
  (thêm sau)
- Wifi và rác tính theo phòng hay theo người? Mỗi phòng có mấy xe?<br>
  (tính theo phòng; xe khai báo theo từng loại cho mỗi lượt thuê)
- P8 và P10 dùng điện nước chung với nhà hay có đồng hồ riêng?<br>
  (dùng chung với nhà – khai báo bằng đồng hồ chung, không cần sửa code)
- Mức giá điện tối đa được thu của người thuê là bao nhiêu (hỏi điện lực)?
- Trong nhà ai được sửa số liệu, ai chỉ xem?<br>
  (ba, mẹ là chủ nhà; em gái (P8) được sửa; bạn (P10) là quản trị hệ thống và người nhà; người thuê chỉ được xem)
- Tài khoản ngân hàng nào nhận tiền phòng (TPBank của mẹ)?<br>
  cập nhật sau
- Phần điện chênh lệch ai chịu?<br>
  (nhà mẫu không có chênh lệch cho người thuê vì thu theo đồng hồ riêng; app vẫn tính và hiển thị chênh lệch, mặc định chủ nhà chịu)
- Hóa đơn điện lực về sau ngày chốt số thì xử lý thế nào?<br>
  (hóa đơn điện lực về ngày 28–29 hằng tháng; kỳ chưa nhập thì giữ Nháp)
- Chia theo hóa đơn điện lực có cho gói Miễn phí không, hay chỉ gói Tiện lợi như hiện tại?
- Giá giữ xe của nhà mẫu theo từng loại: xe tay ga, xe số, xe đạp bao nhiêu?
- Tiền cọc hoàn khi nào?<br>
  (báo trước 30 ngày và ở từ 6 tháng: trừ điện nước, nợ còn lại rồi hoàn cọc; thiếu một trong hai điều kiện: không hoàn cọc, điện nước và tiền phòng đến ngày trả phòng thu riêng; chủ nhà được du di kèm ghi chú)
