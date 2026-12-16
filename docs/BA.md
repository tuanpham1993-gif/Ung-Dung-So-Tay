# BA – Ứng dụng Sổ tay tài chính gia đình

Dec 13, 2026 · @TuanPham

Phân tích nghiệp vụ cho phiên bản 1.0. Đặc tả yêu cầu phần mềm nằm trong tài liệu SRS: Doc.

**Cập nhật 14/12/2026:** app chuyển sang khung thiết lập chung để mỗi nhà tự khai báo cấu trúc, đồng hồ, bảng phí, loại xe và chu kỳ thu tiền; thêm tính tiền theo ngày, giá giữ xe theo loại xe và chia tiền điện theo hóa đơn điện lực (mục 5).

# Phần I – Phân tích nghiệp vụ (BA)

## 1. Tổng quan dự án

Sổ tay tài chính gia đình là một Web App (PWA) thay sổ ghi tay, giúp hộ gia đình có phòng cho thuê quản lý **tiền phòng trọ** và **chi tiêu gia đình** ở cùng một chỗ. Bản đầu phục vụ nhà người làm dự án (4 lầu, 10 phòng, 8 phòng cho thuê), sau đó mở rộng cho các nhà trong xóm.

**Bối cảnh**

- Nhiều hộ cho thuê phòng nhỏ vẫn ghi sổ tay: tự đọc đồng hồ, tự cộng tiền, tự nhắc từng phòng.
- Người thuê ngày càng trả tiền bằng chuyển khoản, nhưng chủ nhà phải tự dò sao kê.
- Quy định về giá điện thu của người thuê được siết chặt từ 25/5/2026.

**Mục tiêu (đề xuất)**

| Mục tiêu | Chỉ số đo |
| --- | --- |
| Lập hóa đơn nhanh | Lập xong hóa đơn cho 10 phòng trong tối đa 15 phút mỗi tháng |
| Không sai sót | 0 hóa đơn sai công thức trong 2 kỳ dùng thử tại nhà |
| Biết ngay phòng chưa đóng | Trạng thái nợ cập nhật trong 1 phút sau khi nhận chuyển khoản (gói Tiện lợi) |
| Mở rộng ra xóm | 10 hộ dùng thử và ít nhất 5 hộ trả phí sau 6 tháng |
| Dùng được cho mọi nhà | Thiết lập được nhà có cấu trúc khác nhà mẫu (một tầng, nhiều dãy, đồng hồ chung) mà không sửa code |

**Phạm vi**

| Trong phạm vi (phiên bản 1) | Ngoài phạm vi (để sau) |
| --- | --- |
| Sổ tiền phòng: phòng, người thuê, điện nước, hóa đơn, thanh toán, cọc | App trên Google Play và App Store |
| Sổ chi tiêu gia đình | AI đọc ảnh đồng hồ, ghi chi tiêu bằng giọng nói |
| Tài khoản riêng cho người nhà và từng phòng | Kế toán, kê khai thuế đầy đủ |
| Thiết lập nhà linh hoạt cho mọi hộ | Ví điện tử, thanh toán thẻ |
| Thanh toán VietQR, gói thuê bao, dùng thử 1 tháng | Báo sự cố, thông báo chung (giai đoạn 2) |

## 2. Các bên liên quan và vai trò người dùng

Ứng dụng có 4 vai trò; người thuê dùng miễn phí, chủ nhà là người trả phí.

| Vai trò | Ai (nhà mẫu) | Nhu cầu chính | Phạm vi dữ liệu |
| --- | --- | --- | --- |
| Chủ nhà | Ba, mẹ | Tính tiền phòng, thu tiền, xem thu chi cả nhà, mua gói | Toàn bộ dữ liệu của hộ |
| Người nhà | Em gái (P8): được sửa; bạn (P10): người nhà, đồng thời là quản trị hệ thống | Cùng xem, nhập liệu giúp | Theo quyền chủ nhà cấp: chỉ xem hoặc được sửa |
| Người thuê | 8 phòng: GĐ Long, Huyền, vợ chồng Trà, chị Mai, Tâm, Quý, Hiền, Vỹ | Xem hóa đơn, trả tiền, sổ chi tiêu riêng | Chỉ phòng mình và sổ chi tiêu của mình |
| Quản trị hệ thống | Người làm app (bạn, P10) | Theo dõi các hộ, kích hoạt và gia hạn gói, đối soát tiền gói, hỗ trợ tài khoản chủ nhà, sửa bảng giá gói | Thông tin hộ, chủ nhà, gói và tài khoản; không xem sổ chi tiêu, hóa đơn, người thuê |

**Bên ngoài hệ thống:** ngân hàng và cổng đối soát chuyển khoản (ví dụ SePay, Casso) báo tiền về; điện lực là nơi quy định mức giá điện tối đa được thu của người thuê.

## 3. Hiện trạng và vấn đề (As-Is)

Hiện nay nhà mẫu ghi mọi thứ bằng sổ tay: mỗi tháng tự đọc đồng hồ điện nước 8 phòng, tự cộng 6 khoản phí, tự nhắc từng phòng.

| Vấn đề hiện tại | Hậu quả |
| --- | --- |
| Ghi sổ giấy | Dễ mất sổ, khó tra lại các tháng trước |
| Tính tay điện, nước, wifi, rác, giữ xe cho 8 phòng | Tốn thời gian, dễ cộng sai |
| Nhớ ai đã đóng bằng trí nhớ và tin nhắn | Sót phòng chưa đóng, ngại nhắc |
| Nhận cả tiền mặt lẫn chuyển khoản | Phải dò sao kê, khó đối soát |
| Không có tổng thu chi của gia đình | Không biết mỗi tháng dư bao nhiêu |
| Giá điện thu của người thuê tự đặt | Có thể bị phạt 20–30 triệu đồng nếu cao hơn mức quy định ([Nghị định 133/2026/NĐ-CP](https://luatvietnam.vn/tin-van-ban-moi/tu-25-5-2026-chu-nha-thu-tien-dien-cua-nguoi-thue-cao-hon-quy-dinh-bi-phat-den-30-trieu-dong-186-108536-article.html)) |
| Hợp đồng không thời hạn, cọc ghi tay | Khó đối chiếu khi người thuê trả phòng |

## 4. Quy trình nghiệp vụ mong muốn (To-Be)

Quy trình chính là chu kỳ thu tiền hằng tháng: chủ nhà chỉ nhập chỉ số, phần còn lại app tự làm.

![chu kỳ thu tiền phòng hằng tháng · 8 bước, 1 nhánh](images/BA-quy-trinh-thu-tien.png)

chu kỳ thu tiền phòng hằng tháng · 8 bước, 1 nhánh

Phòng chưa trả được nhắc lại đến khi trả; chuyển khoản tự khớp theo nội dung, tiền mặt do chủ nhà bấm "Đã thu".

Với đồng hồ chia theo hóa đơn điện lực, mỗi kỳ chủ nhà nhập thêm tổng tiền và tổng số điện trên hóa đơn điện lực trước khi gửi hóa đơn phòng.

**Bắt đầu dùng (một lần cho mỗi hộ)**

1. Chủ nhà đăng ký, hệ thống mở 1 tháng dùng thử gói Tiện lợi.
2. Thiết lập nhà 5 bước: kiểu nhà; cấu trúc (dãy, lầu, phòng – app tự sinh phòng); bảng phí và loại xe; đồng hồ điện nước; chu kỳ thu tiền. Xem trước một hóa đơn mẫu rồi mới dùng.
3. Nhập người thuê của từng phòng: tên, số người, danh sách xe theo loại, tiền cọc, ngày vào ở (vào giữa kỳ thì kỳ đầu tính theo ngày).
4. Cấp tài khoản cho người nhà và từng phòng; người thuê đổi mật khẩu ở lần đăng nhập đầu.

**Hết dùng thử**

1. App nhắc khi còn 10 ngày, 3 ngày và ngày cuối.
2. Chủ nhà chọn gói 1/3/6/12 tháng, quét VietQR; tiền về thì gói tự kích hoạt.
3. Không mua thì về gói Miễn phí; tính năng trả phí bị khóa, dữ liệu giữ nguyên.

**Người thuê trả phòng**

1. Người thuê báo trả phòng; chủ nhà ghi ngày báo. App kiểm tra điều kiện hoàn cọc theo BR-20 (nhà mẫu: báo trước tối thiểu 30 ngày và ở tối thiểu 6 tháng).
2. Chủ nhà chốt chỉ số cuối, tạo hóa đơn cuối kỳ: điện nước theo chỉ số cuối, tiền phòng và các khoản bật tính theo ngày tính đến ngày trả phòng.
3. Tất toán: đủ điều kiện thì hoàn cọc = cọc − nợ còn lại (hóa đơn cuối kỳ) − khấu trừ hư hỏng (có ghi chú); không đủ điều kiện thì không hoàn cọc và người thuê trả riêng hóa đơn cuối kỳ (BR-06, BR-20).
4. Chủ nhà có thể du di: hoàn cọc dù chưa đủ điều kiện, kèm ghi chú lý do (BR-22).
5. Khóa tài khoản phòng, giữ lịch sử; phòng về trạng thái trống.

## 5. Quy tắc nghiệp vụ

App chỉ cung cấp khung chung. Mỗi hộ tự khai báo cấu trúc nhà, đồng hồ, bảng phí, loại xe và chu kỳ thu tiền lúc bắt đầu dùng, và sửa được về sau. Không có giá trị nào của một nhà cụ thể được ghi cứng trong app; nhà mẫu (mục 5.7) chỉ là dữ liệu ví dụ và dữ liệu kiểm thử.

### 5.1 Cấu trúc nhà

Hộ → Khu/dãy (tùy chọn) → Lầu (tùy chọn) → Phòng. Nhà chỉ có một dãy thì ẩn cấp dãy; dãy trọ một tầng thì ẩn cấp lầu. Tên dãy, lầu, phòng do chủ nhà tự đặt. Mỗi phòng thuộc một trong bốn loại: cho thuê, người nhà (không tính tiền), trống, ngưng sử dụng (đang sửa chữa).

|  | Nhà mẫu | Dãy trọ (ví dụ) | Khu trọ 2 dãy (ví dụ) |
| --- | --- | --- | --- |
| Cấu trúc | 1 dãy, 4 lầu, 10 phòng | 1 dãy, 1 tầng, 12 phòng | Dãy A 8 phòng, dãy B 6 phòng |
| Phòng người nhà | P8, P10 | Không có | 1 phòng |
| Đồng hồ | Riêng từng phòng; P8, P10 dùng chung với nhà | Điện riêng; không có đồng hồ nước | Riêng từng phòng |
| Cấp hiện trên app | Lầu → Phòng | Chỉ Phòng | Dãy → Phòng |

### 5.2 Đồng hồ điện nước

đồng hồ là đối tượng riêng, không mặc định mỗi phòng một cái. Mỗi đồng hồ thuộc một trong ba kiểu:

| Kiểu | Cách tính | Ví dụ |
| --- | --- | --- |
| Riêng | Gắn một phòng; tiền = số tiêu thụ × đơn giá | Phòng cho thuê của nhà mẫu |
| Chung | Gắn nhiều phòng; số tiêu thụ chia đều, theo số người hoặc theo tỉ lệ chủ nhà đặt (BR-13) | P8, P10 dùng chung đồng hồ với nhà |
| Không có đồng hồ | Khoản đó tính theo người, theo phòng hoặc khoán | Nước 100.000đ/người ở dãy trọ |

### 5.3 Khoản phí và cách tính

mỗi khoản phí gồm tên, cách tính, đơn giá, phạm vi áp dụng (cả nhà, một dãy, một lầu hoặc từng phòng), bật/tắt, và có tính theo ngày hay không.

| Cách tính | Công thức | Ví dụ |
| --- | --- | --- |
| Theo chỉ số | (Chỉ số mới − chỉ số cũ) × đơn giá | Điện, nước có đồng hồ |
| Chia theo hóa đơn điện lực | Số điện của phòng × đơn giá bình quân của kỳ (BR-14) | Điện – cách khuyến nghị |
| Theo người | Số người × đơn giá | Nước khoán theo người |
| Theo phòng | Số tiền cố định mỗi kỳ | Tiền phòng, wifi, rác |
| Theo xe | Σ (số xe từng loại × giá loại xe) (BR-16) | Giữ xe |
| Khoán | Số tiền cố định, chủ nhà sửa được từng kỳ | Phí vệ sinh chung |
| Một lần | Chỉ thu khi vào ở hoặc trả phòng | Tiền cọc, phí dọn phòng |

Giá đặt theo ba cấp: chung của hộ, theo dãy hoặc lầu, riêng từng phòng; cấp hẹp hơn ghi đè cấp rộng hơn (BR-02). Chủ nhà áp dụng hàng loạt cho cả lầu hoặc dãy, rồi chỉ sửa những phòng khác giá.

### 5.4 Tiền điện

app không tính giá bậc thang như điện lực. Chủ nhà chọn một trong hai cách cho mỗi đồng hồ điện:

- **Chia theo hóa đơn điện lực (khuyến nghị):** mỗi kỳ chủ nhà nhập tổng tiền và tổng số điện trên hóa đơn điện lực; đơn giá bình quân = tổng tiền ÷ tổng số điện; tiền điện của phòng = số điện của phòng × đơn giá bình quân.
- **Đơn giá cố định (lựa chọn phụ):** chủ nhà tự đặt đơn giá mỗi số; app cảnh báo khi đơn giá vượt mức tối đa chủ nhà khai báo theo hướng dẫn của điện lực (BR-09).

Dù dùng cách nào, khi đã nhập hóa đơn điện lực app luôn tính và hiển thị phần chênh lệch = tiền hóa đơn điện lực − tổng tiền điện thu của các phòng (điện dùng chung, hao hụt, phòng người nhà). Hộ chọn cách xử lý: chủ nhà chịu (mặc định) hoặc chia thêm cho các phòng theo số điện (BR-21).

Nhà mẫu: mỗi phòng cho thuê có đồng hồ riêng, thu theo đơn giá cố định nên không phát sinh chênh lệch cho người thuê; vẫn nhập hóa đơn điện lực để app tính phần chênh lệch của nhà (điện dùng chung, P8, P10). Hóa đơn điện lực về ngày 28–29 hằng tháng.

### 5.5 Giữ xe theo loại xe

mỗi hộ tự tạo danh sách loại xe và giá giữ xe của từng loại; người thuê khai báo xe theo loại (biển số tùy chọn). Khoảng giá tham khảo, mỗi hộ tự chốt một giá cho từng loại:

| Loại xe | Giá tham khảo/tháng | Ghi chú |
| --- | --- | --- |
| Xe tay ga | 200.000 – 300.000đ |  |
| Xe số | 150.000 – 200.000đ |  |
| Xe đạp | Chủ nhà tự đặt | Hộ thêm hoặc bớt loại xe tùy ý |

### 5.6 Chu kỳ thu tiền và tính theo ngày

mỗi hộ tự cài ngày chốt số, hạn đóng, ngày nhắc; kiểu thu (tiền phòng thu trước và điện nước thu sau, hoặc thu tất cả cuối kỳ); làm tròn (không làm tròn, làm tròn tổng hóa đơn đến 1.000đ, hoặc làm tròn từng dòng đến 1.000đ). Kiểu thu trước: lúc vào ở thu một tháng tiền phòng tính từ ngày vào; lần thu đầu tiên thu tiếp phần còn lại của kỳ sau để từ đó thu tròn kỳ.

Tính theo ngày (có trong MVP): người vào hoặc ra giữa kỳ thì mỗi khoản bật tính theo ngày (tiền phòng, wifi, rác, giữ xe, theo người) = đơn giá tháng × số ngày ở ÷ số ngày của kỳ (BR-15). Điện nước vẫn tính theo chỉ số thực tế. Khoản tắt tính theo ngày thì tính tròn tháng.

Ví dụ: tiền phòng 2.000.000đ, vào ở ngày 16 của tháng có 31 ngày → ở 16 ngày → 2.000.000 × 16 ÷ 31 = 1.032.258đ (làm tròn 1.000đ nếu bật: 1.032.000đ).

### 5.7 Ví dụ: bảng phí của nhà mẫu

| Khoản | Cách tính | Đơn giá |
| --- | --- | --- |
| Tiền phòng | Cố định theo phòng | 1.400.000 – 3.000.000đ tùy phòng |
| Điện | Đơn giá cố định (có thể chuyển sang chia theo hóa đơn điện lực) | 3.500đ/số |
| Nước | (Chỉ số mới − chỉ số cũ) × đơn giá | 20.000đ/khối |
| Wifi | Cố định theo phòng | 50.000đ/tháng |
| Rác | Cố định theo phòng | 20.000đ/tháng |
| Giữ xe | Σ (số xe từng loại × giá loại xe) | Xe máy 200.000đ/xe/tháng (chưa tách theo loại) |
| Tiền cọc | 1 tháng tiền phòng | Thu một lần khi vào ở |

### 5.8 Công thức hóa đơn tháng

```
Tổng = Tiền phòng + Tiền điện + Tiền nước + Σ phí cố định + Σ (số xe từng loại × giá loại xe)
```

Khoản bật tính theo ngày được nhân với (số ngày ở ÷ số ngày của kỳ); mỗi dòng làm tròn về đồng (BR-18).

Ví dụ P3 (vợ chồng Trà, số liệu mẫu, ở đủ tháng, đơn giá điện cố định): 2.800.000 + 92 × 3.500 + 5 × 20.000 + 50.000 + 20.000 + 2 × 200.000 = **3.692.000đ**.

### 5.9 Quy tắc

#### BR-01

Chỉ số mới của một đồng hồ phải lớn hơn hoặc bằng chỉ số cũ; nhỏ hơn (thay đồng hồ) thì bắt buộc nhập lý do và chỉ số đầu của đồng hồ mới.

#### BR-02

Giá riêng của phòng ghi đè giá theo dãy/lầu; giá theo dãy/lầu ghi đè giá chung của hộ.

#### BR-03

Hóa đơn đã gửi không sửa trực tiếp; mọi thay đổi tạo bản điều chỉnh và lưu lịch sử.

#### BR-04

Trạng thái hóa đơn: Nháp → Đã gửi → Đã trả một phần → Đã thanh toán; qua hạn đóng mà chưa trả đủ thì là Quá hạn.

#### BR-05

Chuyển khoản tự khớp theo nội dung (mã phòng + kỳ) và số tiền; không khớp thì chờ chủ nhà xác nhận.

#### BR-06

Tiền cọc mặc định bằng 1 tháng tiền phòng, sửa được. Khi trả phòng và đủ điều kiện hoàn cọc (BR-20): số hoàn lại = cọc − nợ còn lại (hóa đơn cuối kỳ) − khấu trừ hư hỏng (có ghi chú).

#### BR-07

Hợp đồng không thời hạn: lưu ngày bắt đầu; nhắc chủ nhà xem lại giá mỗi 12 tháng.

#### BR-08

Phòng người nhà, phòng trống và phòng ngưng sử dụng không tạo hóa đơn.

#### BR-09

Khi dùng đơn giá điện cố định: cảnh báo nếu đơn giá cao hơn mức tối đa chủ nhà khai báo theo hướng dẫn của điện lực.

#### BR-10

Người thuê chỉ xem dữ liệu phòng mình; sổ chi tiêu cá nhân chỉ chủ sổ xem được.

#### BR-11

Kỳ tính tiền theo tháng; ngày chốt số và hạn đóng do từng hộ cài đặt.

#### BR-12

Tiền phòng đã thu tự ghi thành khoản thu trong sổ chi tiêu của hộ chủ nhà.

#### BR-13

Đồng hồ chung: số tiêu thụ chia cho các phòng gắn với đồng hồ theo cách chủ nhà chọn (chia đều, theo số người, theo tỉ lệ); phần của phòng người nhà, phòng trống không tính tiền.

#### BR-14

Chia theo hóa đơn điện lực: đơn giá bình quân = tổng tiền ÷ tổng số điện trên hóa đơn điện lực của kỳ; tiền điện phòng = số điện của phòng × đơn giá bình quân. Kỳ chưa nhập hóa đơn điện lực thì hóa đơn phòng dùng cách này giữ ở trạng thái Nháp.

#### BR-15

Tính theo ngày: số ngày ở = ngày trả phòng − ngày vào ở (tính ngày vào, không tính ngày trả phòng); khoản bật tính theo ngày = đơn giá tháng × số ngày ở ÷ số ngày của kỳ.

#### BR-16

Giữ xe theo loại: mỗi hộ tự đặt danh sách loại xe và giá; phí giữ xe = Σ (số xe từng loại × giá loại xe).

#### BR-17

Đổi giá có hiệu lực từ kỳ chủ nhà chọn; hóa đơn đã lập giữ nguyên giá cũ.

#### BR-18

Làm tròn: mỗi dòng phí làm tròn về đồng; làm tròn đến 1.000đ (nếu hộ bật) chỉ áp dụng cho tổng hóa đơn.

#### BR-19

Thêm, bớt, đổi tên phòng hoặc đổi đồng hồ không làm thay đổi hóa đơn đã lập.

#### BR-20

Điều kiện hoàn cọc, mỗi hộ tự cài: số ngày báo trước tối thiểu và thời gian ở tối thiểu (nhà mẫu: báo trước 30 ngày và ở từ 6 tháng trở lên, tính từ ngày vào ở đến ngày trả phòng). Đủ cả hai điều kiện thì hoàn cọc theo BR-06. Thiếu một trong hai thì không hoàn cọc; hóa đơn cuối kỳ (điện nước theo chỉ số, tiền phòng tính đến ngày trả phòng) người thuê trả riêng, không trừ vào cọc. App tự đề xuất, chủ nhà xác nhận khi tất toán.

#### BR-22

Du di hoàn cọc: chủ nhà được quyết định khác đề xuất của app (ví dụ người thuê ở lâu nhưng chỉ báo trước 10–20 ngày vẫn được hoàn cọc). Khi du di bắt buộc nhập ghi chú lý do; app lưu ghi chú vào lượt thuê và ghi audit log.

#### BR-23

Quản trị hệ thống chỉ xem thông tin hộ, chủ nhà, gói, số phòng và tiền gói; không xem sổ chi tiêu, hóa đơn tiền phòng, thông tin người thuê. Mọi thao tác quản trị (kích hoạt tay, khớp tay, đặt lại mật khẩu, khóa tài khoản, sửa bảng giá) bắt buộc ghi lý do và lưu audit log.

#### BR-21

Phần chênh lệch điện = tiền hóa đơn điện lực − tổng tiền điện thu của các phòng; luôn hiển thị cho chủ nhà khi đã nhập hóa đơn điện lực; xử lý theo cài đặt của hộ: chủ nhà chịu (mặc định) hoặc chia thêm cho các phòng theo số điện.

## 6. Mô hình kinh doanh

Người thuê dùng miễn phí. Chủ nhà được dùng thử 1 tháng đầy đủ gói Tiện lợi, sau đó mua gói hoặc tự về gói Miễn phí, dữ liệu giữ nguyên.

### 6.1 Các gói

| Gói | Dành cho | Gồm có |
| --- | --- | --- |
| Miễn phí | Tối đa 10 phòng | Sổ chi tiêu, nhập điện nước bằng tay, tự tính hóa đơn, mã VietQR, xuất Excel, tin phòng trống |
| Tiện lợi | Tối đa 10 phòng | Miễn phí + tài khoản riêng từng phòng, tự gạch nợ khi chuyển khoản, tự nhắc phòng chưa đóng, hợp đồng và tiền cọc, tính điện theo hóa đơn điện lực, báo cáo cả năm |
| Nhà lớn | Trên 10 phòng, nhiều dãy | Tiện lợi + quản lý nhiều dãy |

### 6.2 Bảng giá (đề xuất, chốt sau khi hỏi 5–10 hộ đầu tiên)

| Thời hạn | Tiện lợi | Nhà lớn |
| --- | --- | --- |
| 1 tháng | 39.000đ | 79.000đ |
| 3 tháng (nổi bật) | 99.000đ | 199.000đ |
| 6 tháng | 189.000đ | 379.000đ |
| 12 tháng | 349.000đ | 699.000đ |

### 6.3 Thu tiền gói và hết hạn

- Thanh toán bằng VietQR có nội dung riêng của từng hộ; cổng đối soát báo về, gói tự kích hoạt. Trả tiền mặt thì quản trị kích hoạt tay.
- Nhắc gia hạn trước 7 ngày và 1 ngày; sau khi hết hạn có 7 ngày ân hạn, rồi về gói Miễn phí. Không bao giờ xóa dữ liệu.
- Dùng thử nên bắt đầu ngay trước ngày thu tiền phòng, để tháng đầu trùng một kỳ thu tiền.

### 6.4 Chi phí vận hành (ước tính)

giai đoạn thử dùng gói miễn phí của dịch vụ đám mây, gần như 0đ; khi có khách trả phí chuyển sang VPS khoảng 100–200 nghìn đồng/tháng, hòa vốn với khoảng 6 hộ mua gói 3 tháng.

### 6.5 Trang quản trị

dành cho người làm app, dùng trên máy tính hoặc điện thoại. Gồm:

- **Tổng quan:** số hộ theo trạng thái (dùng thử, trả phí, ân hạn, miễn phí), doanh thu gói trong tháng, hộ sắp hết hạn trong 7 ngày.
- **Danh sách hộ:** tìm theo tên hộ, số điện thoại chủ nhà; lọc theo gói và trạng thái; xem chi tiết hộ gồm chủ nhà, gói, ngày hết hạn, số phòng, lịch sử trả tiền gói.
- **Kích hoạt và gia hạn tay:** khi chủ nhà trả tiền mặt hoặc chuyển khoản sai nội dung; bắt buộc ghi lý do.
- **Đối soát tiền gói:** xem giao dịch chuyển khoản vào tài khoản của app; giao dịch chưa khớp thì quản trị khớp tay với hộ.
- **Hỗ trợ tài khoản:** đặt lại mật khẩu chủ nhà (mật khẩu tạm, bắt đổi ở lần đăng nhập sau), khóa và mở khóa tài khoản khi vi phạm.
- **Bảng giá gói:** sửa giá, thời hạn, giới hạn phòng, số ngày dùng thử và ân hạn; giá mới chỉ áp cho lần mua sau.
- **Nhật ký quản trị:** mọi thao tác của quản trị được ghi lại kèm người làm, thời điểm và lý do.

Quản trị chỉ thấy thông tin để vận hành gói và hỗ trợ; không thấy sổ chi tiêu, hóa đơn tiền phòng và thông tin người thuê của bất kỳ hộ nào (BR-23).

## 7. Giả định, ràng buộc, rủi ro

**Giả định**

- Chủ nhà và người thuê có điện thoại thông minh, có Internet.
- Ở nhà mẫu wifi và rác tính theo phòng; các nhà khác tự chọn cách tính.
- Giai đoạn 1 nhập chỉ số điện nước bằng tay.
- Không giả định mỗi phòng có đồng hồ riêng; ở nhà mẫu P8 và P10 dùng chung đồng hồ với nhà.
- Chủ nhà nhận được hóa đơn điện lực hằng tháng (bản giấy hoặc trên ứng dụng của điện lực) để nhập tổng tiền và tổng số điện.

**Ràng buộc**

- Phát hành dạng Web App (PWA), chưa lên Google Play và App Store để tiết kiệm chi phí.
- iPhone ở Việt Nam không cài app ngoài App Store, nên PWA là cách duy nhất miễn phí cho người dùng iPhone.
- Google bắt đầu yêu cầu xác minh nhà phát triển cho cả app cài ngoài cửa hàng và sẽ mở rộng toàn cầu năm 2027 ([Android Developers](https://developer.android.com/blog/posts/android-developer-verification-rolling-out-to-all-developers-on-play-console-and-android-developer-console)).
- Ngân sách giai đoạn thử gần 0đ; một người phát triển.

**Rủi ro**

| Rủi ro | Mức độ | Cách giảm |
| --- | --- | --- |
| Người lớn tuổi thấy khó dùng | Cao | Chữ to, ít bước; người làm app cài đặt giúp lần đầu |
| Mất dữ liệu khi dùng hạ tầng miễn phí | Cao | Sao lưu tự động hằng ngày, cho xuất Excel bất cứ lúc nào |
| Lộ dữ liệu người thuê | Cao | Kiểm tra quyền ở máy chủ cho mọi yêu cầu, HTTPS, chính sách bảo mật |
| Thu tiền điện sai quy định | Trung bình | Cảnh báo đơn giá, chế độ chia theo hóa đơn điện lực |
| Khách không trả phí sau dùng thử | Trung bình | Dùng thử trùng kỳ thu tiền, gói 3 tháng dưới 100.000đ |
| Gói miễn phí của hạ tầng đổi điều kiện | Trung bình | Đóng gói bằng Docker để chuyển sang VPS trong 1 ngày |
| Thiết lập phức tạp làm chủ nhà bỏ cuộc | Trung bình | Mẫu nhà có sẵn, app tự sinh phòng, giá trị mặc định hợp lý, xem trước hóa đơn mẫu; người làm app cài giúp lần đầu |
| Hóa đơn điện lực về sau ngày chốt số | Trung bình | Nhà mẫu nhận hóa đơn ngày 28–29; app nhắc chủ nhà nhập hóa đơn điện lực; kỳ chưa nhập thì hóa đơn phòng chia theo hóa đơn điện lực giữ ở Nháp (BR-14) |
