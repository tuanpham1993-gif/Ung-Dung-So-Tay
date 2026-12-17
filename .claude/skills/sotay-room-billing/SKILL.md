---
name: "sotay-room-billing"
description: "Phát triển và bảo trì sổ tiền phòng của dự án Sổ tay tài chính gia đình: thiết lập nhà, bảng phí, đồng hồ, loại xe, hóa đơn, tính theo ngày, tiền điện, VietQR, thanh toán, webhook, trả phòng và hoàn cọc. Dùng khi làm hoặc sửa phần hóa đơn và thu tiền phòng."
---

# Sổ tiền phòng và hóa đơn — Sổ tay tài chính gia đình

Tài liệu: `docs/SRS.md`, `docs/BA.md`. Luật chung của dự án: `AGENTS.md` (ưu tiên hơn skill này nếu khác nhau).

Phạm vi: SRS 3.2 (SET), 3.3 (ROOM), 3.5 (TEN); BA mục 4, 5 (BR-01..BR-23). Kiến trúc Router → Service → Repository → Model. Kiểm tra quyền dùng dependency của module auth.

## Nguyên tắc
- **Khung chung:** không hard-code số phòng, đơn giá, ngày chốt, hạn đóng, mốc hoàn cọc, tài khoản nhận tiền. Tất cả là cài đặt của hộ.
- Mọi số tiền là `int` (đồng); cấm `float`. Nhân trước, chia sau, làm tròn một lần ở mỗi dòng (BR-18).
- Công thức đặt trong một module tính toán thuần (không truy cập DB) để kiểm thử.
- Đơn giá áp dụng: giá riêng phòng > giá dãy/lầu > giá chung hộ (BR-02), lấy theo lịch sử giá có hiệu lực tại kỳ (BR-17).

## Thiết lập nhà (FR-SET-01..09)
- Trình thiết lập 5 bước: kiểu nhà; cấu trúc (nhập số dãy, lầu, phòng mỗi lầu → tự sinh phòng); bảng phí và loại xe từ mẫu; đồng hồ; chu kỳ. Kết thúc bằng xem trước một hóa đơn mẫu.
- Dãy và lầu là cấp tùy chọn; đổi cấu trúc không đổi hóa đơn đã lập (BR-19).
- Loại phòng: cho thuê, người nhà, trống, ngưng sử dụng. Chỉ phòng cho thuê có lượt thuê hiệu lực mới có hóa đơn (BR-08).

## Cách tính khoản phí
| Cách tính | Công thức |
|---|---|
| Theo chỉ số | (mới − cũ) × đơn giá |
| Chia theo hóa đơn điện lực | số điện phòng × tổng tiền ÷ tổng số điện (BR-14) |
| Theo người | số người × đơn giá |
| Theo phòng | cố định mỗi kỳ |
| Theo xe | Σ (số xe từng loại × giá loại xe) (BR-16) |
| Khoán | số tiền cố định, sửa được từng kỳ |
| Một lần | chỉ thu khi vào ở hoặc trả phòng |

## Đồng hồ và tiền điện
- Đồng hồ riêng (một phòng), chung (nhiều phòng: chia đều, theo người, theo tỉ lệ — BR-13), hoặc không có đồng hồ. Phần của phòng người nhà/phòng trống không tính tiền.
- BR-01: chỉ số mới ≥ cũ; nhỏ hơn thì bắt buộc lý do và chỉ số đầu đồng hồ mới; tiêu thụ = (cuối đồng hồ cũ − cũ) + (mới − đầu đồng hồ mới).
- Không tính giá bậc thang. Hai cách cho mỗi đồng hồ điện: chia theo hóa đơn điện lực (khuyến nghị) hoặc đơn giá cố định kèm cảnh báo vượt mức tối đa hộ khai báo (BR-09, chỉ cảnh báo, không chặn).
- BR-14: kỳ chưa nhập hóa đơn điện lực thì hóa đơn phòng dùng cách chia này giữ ở Nháp. App nhắc nhập hóa đơn điện lực theo ngày hộ cài (nhà mẫu nhận ngày 28–29).
- BR-21: khi đã nhập hóa đơn điện lực, luôn tính và hiển thị chênh lệch = tiền hóa đơn điện lực − tổng tiền điện thu của các phòng (cả hai cách tính). Xử lý theo cài đặt hộ: chủ nhà chịu (mặc định) hoặc chia thêm cho các phòng theo số điện.

## Hóa đơn tháng
Tổng = Tiền phòng + Tiền điện + Tiền nước + Σ phí cố định + Σ (số xe từng loại × giá loại xe)
- BR-15 tính theo ngày: số ngày ở = ngày trả phòng − ngày vào ở (tính ngày vào, không tính ngày trả). Khoản bật tính theo ngày = đơn giá tháng × số ngày ở ÷ số ngày của kỳ. Điện nước luôn theo chỉ số thực tế.
- BR-18: mỗi dòng làm tròn về đồng; làm tròn 1.000đ (nếu bật) chỉ áp cho tổng.
- Tạo cho mọi phòng cho thuê có lượt thuê hiệu lực; xem trước (Nháp) rồi gửi; idempotent theo (phòng, kỳ); `invoice_lines` lưu ảnh chụp giá và số ngày tính.
- BR-03: hóa đơn đã gửi không sửa trực tiếp, tạo bản điều chỉnh. BR-04: Nháp → Đã gửi → Đã trả một phần → Đã thanh toán; quá hạn chưa đủ là Quá hạn.
- Hiệu năng: 10 phòng dưới 3 giây (NFR-01).

## Thanh toán
- VietQR: `transfer_code` duy nhất (mã phòng + kỳ), đúng số tiền còn phải trả.
- Tiền mặt: nút "Đã thu" tạo payment, ghi người xác nhận.
- Webhook (SePay/Casso): xác thực chữ ký; lưu `bank_transactions` trước, chống trùng; BR-05 khớp theo nội dung và số tiền, không khớp thì vào hàng chờ chủ nhà xác nhận. Tự khớp chỉ khi hộ có gói Tiện lợi trở lên.
- BR-12: mỗi payment ghi đúng một khoản thu vào sổ chi tiêu hộ qua service chi tiêu.
- Audit log mọi thay đổi hóa đơn, thanh toán.

## Trả phòng và hoàn cọc (FR-ROOM-09)
1. Ghi ngày người thuê báo trả phòng.
2. Hóa đơn cuối kỳ: điện nước theo chỉ số cuối; tiền phòng và khoản bật tính theo ngày tính đến ngày trả phòng.
3. BR-20 điều kiện hoàn cọc (hộ tự cài; nhà mẫu: báo trước ≥ 30 ngày VÀ ở ≥ 6 tháng tính từ ngày vào đến ngày trả).
   - Đủ cả hai: hoàn = cọc − nợ còn lại (hóa đơn cuối kỳ) − khấu trừ hư hỏng có ghi chú (BR-06); kết quả âm = người thuê còn nợ.
   - Thiếu một trong hai: không hoàn cọc; hóa đơn cuối kỳ thu riêng, không trừ vào cọc.
4. App chỉ ĐỀ XUẤT; chủ nhà xác nhận. BR-22 du di: chủ nhà được quyết định khác đề xuất, bắt buộc ghi chú lý do, lưu vào lượt thuê và audit log.
5. Khóa tài khoản phòng, giữ lịch sử; phòng về trạng thái trống.

## Kiểm thử bắt buộc (NFR-08)
- P3: 2.800.000 + 92 số × 3.500 + 5 khối × 20.000 + wifi 50.000 + rác 20.000 + 2 xe máy × 200.000 → **3.692.000đ**.
- P8, P10 (phòng người nhà) không sinh hóa đơn.
- Vào ở ngày 16 tháng 31 ngày, tiền phòng 2.000.000đ → 1.032.258đ (không làm tròn).
- Vào ngày 10, trả ngày 25 cùng tháng → 15 ngày.
- Hóa đơn điện lực 1.000.000đ / 400 số → đơn giá bình quân 2.500đ; phòng 92 số → 230.000đ.
- Hóa đơn điện lực 1.000.000đ, thu từ các phòng 900.000đ → chênh lệch 100.000đ.
- 1 xe tay ga + 1 xe số tính đúng theo giá từng loại.
- Đổi giá từ kỳ sau → hóa đơn kỳ trước không đổi.
- Chỉ số mới < cũ không có lý do → từ chối.
- Webhook trùng 2 lần → một payment; sai nội dung/số tiền → hàng chờ.
- Ở 8 tháng, báo trước 30 ngày, cọc 2.800.000đ, nợ cuối kỳ 422.000đ → đề xuất hoàn 2.378.000đ.
- Ở 8 tháng, báo trước 10 ngày → đề xuất không hoàn cọc; ở 4 tháng dù báo đủ → không hoàn cọc.
- Ở 8 tháng, báo trước 15 ngày, chủ nhà du di → bắt buộc ghi chú, cọc được hoàn, có audit log.
- Tiền phòng đã thu xuất hiện đúng một lần trong sổ chi tiêu hộ.

## Chưa chốt — để là cài đặt, không tự quyết
Ngày chốt số và hạn đóng; mức giá điện tối đa; giá xe từng loại của nhà mẫu; gói Miễn phí có được chia theo hóa đơn điện lực không (làm dạng công tắc theo gói).