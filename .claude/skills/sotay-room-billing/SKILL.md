---
name: "sotay-room-billing"
description: "Phát triển và bảo trì sổ tiền phòng của dự án Sổ tay tài chính gia đình: thiết lập nhà, bảng phí, đồng hồ, loại xe, hóa đơn, tính theo ngày, tiền điện, VietQR, thu tiền, trả phòng, hoàn cọc, kiểm đồ đạc và giá đền. Dùng khi làm hoặc sửa phần hóa đơn và thu tiền phòng."
---

# Sổ tiền phòng và hóa đơn — Sổ tay tài chính gia đình (theo BA/SRS bản 1.1)

**Tài liệu:**
- `docs/SRS.md`, `docs/BA.md` (bản 1.1).
- `docs/THAY-DOI-1.1.md`: danh sách thay đổi và việc sửa code.
- Luật chung: `AGENTS.md`. `AGENTS.md` được ưu tiên hơn skill này nếu hai bên khác nhau.

**Phạm vi:**
- SRS 3.2 (SET), 3.3 (ROOM), 3.5 (TEN).
- BA mục 4, 5 (BR-01..BR-41; BR-12 đã bỏ).
- Kiến trúc Router → Service → Repository → Model. Kiểm tra quyền dùng dependency của module auth.

**Mã yêu cầu:** giữ đúng mã của bản 1.0. Ví dụ FR-ROOM-04 là lập hóa đơn, FR-ROOM-06 là thu tiền, FR-ROOM-09 là trả phòng. Yêu cầu mới bắt đầu từ FR-ROOM-14. Không tự đánh lại số.

## Nguyên tắc
- **Khung chung:** không hard-code số phòng, đơn giá, ngày chốt, hạn đóng, mốc hoàn cọc, tài khoản nhận tiền, giá đền. Tất cả là cài đặt của hộ.
- **Tiền:** mọi số tiền là `int` (đồng); cấm `float`. Nhân trước, chia sau.
- **Làm tròn theo cài đặt hộ (BR-18):**
  - Ba cách: `none` (không làm tròn), `total` (tròn tổng đến 1.000đ), `line` (tròn từng dòng đến 1.000đ).
  - Luôn làm tròn **nửa lên** (≥ 500 lên).
- **Công thức** đặt trong một module tính toán thuần, không truy cập DB, để kiểm thử được.
- **Đơn giá áp dụng:** giá riêng phòng > giá dãy/lầu > giá chung hộ (BR-02). Lấy theo lịch sử giá có hiệu lực từ tháng áp dụng (BR-17).
- **Không còn lựa chọn "kiểu thu"** (trả trước / trả sau). Tiền phòng luôn **thu trước**; phí cố định và điện nước luôn **thu sau**.

## Hai loại khoảng thời gian (BR-11, BR-27)
- **Tháng tính tiền** = tháng lịch, từ ngày 1 đến ngày cuối tháng. Dùng cho tiền phòng và phí cố định (rác, wifi, xe, theo người).
- **Kỳ chốt số** = từ lần chốt trước đến lần chốt này. Dùng cho điện nước và hóa đơn điện lực.
  - Ngày chốt do chủ hộ ghi ở **lần chốt số đầu tiên**; thiết lập nhà không hỏi ngày chốt.
  - Ngày 29–31 gặp tháng ngắn thì chốt vào ngày cuối tháng.
- Trên giao diện, "Việc của kỳ" và ô "Kỳ 11/2026" nghĩa là tháng tính tiền.

## Các loại hóa đơn
Có 4 loại: `move_in`, `monthly`, `final`, `adjustment`.

| Loại | Gồm |
|---|---|
| Vào ở (`move_in`) | Cọc + tiền phòng của tháng vào ở. Vào giữa tháng thì tính theo ngày |
| Tháng (`monthly`) | **Hóa đơn tổng, mỗi phòng một hóa đơn mỗi tháng** (xem quy trình dưới bảng) |
| Cuối (`final`) | Nợ kỳ cuối khi trả phòng: điện nước từ lần chốt có số gần nhất đến chỉ số cuối, cộng các hóa đơn còn nợ |
| Điều chỉnh (`adjustment`) | Sửa hóa đơn đã gửi (BR-03), tham chiếu hóa đơn gốc |

**Quy trình hóa đơn tháng:**
1. Hóa đơn nháp có sẵn tiền phòng của tháng đang bắt đầu và phí cố định của tháng trước.
2. Ngày chốt nhập chỉ số; điện nước tự thêm vào **cùng hóa đơn**.
3. Xem trước, rồi gửi **một lần**.

**Không có hóa đơn bổ sung điện nước.** Các trường hợp đặc biệt:
- **Lần chốt trong chính tháng vào ở không thu điện nước.** Số dùng cộng vào lần chốt tháng sau.
- **Phòng thiếu chỉ số ở ngày chốt:** mặc định chờ có số. Chủ hộ có thể bấm "Gửi trước tiền phòng":
  - hóa đơn tháng đó chỉ gồm tiền phòng và phí cố định tháng trước;
  - lần chốt sau tính **một dòng điện nước gộp hai kỳ**, theo **đơn giá của kỳ sau**;
  - trả phòng trước đó thì phần chưa thu tính vào hóa đơn cuối.
- **Chống lập trùng:** ràng buộc duy nhất (lượt thuê, tháng, loại) cho `move_in`, `monthly`, `final`. Lập lại không nhân đôi.

## Tính theo ngày (BR-15)
- Số ngày ở = ngày trả phòng − ngày vào ở: **tính ngày vào, không tính ngày trả**. Ví dụ vào ngày 10, trả ngày 25 thì 15 ngày.
  - Code cũ có tính cả ngày trả: phải sửa.
- Khoản bật tính theo ngày = đơn giá tháng × số ngày ở trong tháng ÷ **số ngày của tháng lịch đó**.
- Điện nước luôn theo chỉ số thực tế.

## Cách tính khoản phí
| Cách tính | Công thức |
|---|---|
| Theo chỉ số | (mới − cũ) × đơn giá |
| Chia theo hóa đơn điện lực | số điện phòng × tổng tiền ÷ tổng số điện của kỳ chốt số (BR-14) |
| Theo người | số người × đơn giá |
| Theo phòng | cố định mỗi tháng |
| Theo xe | Σ (số xe từng loại × giá loại xe) (BR-16) |
| Khoán | số tiền cố định, sửa được từng tháng |
| Khi trả phòng | thu một lần lúc tất toán (ví dụ phí vệ sinh) |

Tiền cọc **không phải khoản phí**: cọc chỉ lưu ở lượt thuê và thu bằng hóa đơn vào ở. Cọc là tiền giữ hộ, không phải thu nhập.

## Đồng hồ và tiền điện
- **Đồng hồ riêng, chung hoặc không có** (BR-13). Đồng hồ có `serial`.
  - Đồng hồ chung chia đều, theo người hoặc theo tỉ lệ. Phần dư do làm tròn dồn cho phòng có phần lẻ lớn nhất, để tổng các phần bằng đúng tổng.
  - Phần của phòng người nhà hoặc phòng trống không tính tiền.
- **BR-01:** chỉ số mới phải ≥ chỉ số cũ. Nhỏ hơn thì bắt buộc nhập lý do và chỉ số đầu của đồng hồ mới.
- **Không tính giá bậc thang.** Mỗi đồng hồ điện chọn một trong hai cách:
  - chia theo hóa đơn điện lực;
  - đơn giá cố định, kèm cảnh báo khi vượt trần (BR-09).
- **Hóa đơn điện lực** có tổng tiền, tổng số điện, ngày đầu, ngày cuối. Nó gắn với kỳ chốt số chứa ngày cuối. Kỳ chưa nhập hóa đơn điện lực thì hóa đơn dùng cách chia này giữ ở Nháp.
- **Chênh lệch điện (BR-21)** = tiền hóa đơn điện lực − tổng tiền điện thu của các phòng.
  - Mặc định chủ nhà chịu. Hộ có thể chọn chia thêm cho các phòng theo số điện.
  - Khi chia thêm, kiểm đơn giá thực thu của từng phòng; vượt trần thì chặn.

## Trạng thái, hạn đóng, thanh toán
- **Trạng thái (BR-04):** `draft` → `sent` → `partially_paid` → `paid`; nháp hủy được (`cancelled`).
  - **Quá hạn là trường tính**, không lưu thành trạng thái.
  - Trả thừa thì phần dư vào `tenancy_balances`, tự trừ vào hóa đơn tháng sau.
- **Hạn đóng:** `due_days` = số ngày sau khi gửi hóa đơn (nhà mẫu 3 ngày). Gửi ngày 10/4 thì hạn 13/4. Code cũ lưu hạn theo ngày trong tháng: phải sửa.
- **Mã chuyển khoản (BR-05):** mỗi hóa đơn có `transfer_code` ngắn, duy nhất, nằm sẵn trong nội dung VietQR. Hóa đơn có `public_token` để xem không cần đăng nhập và gửi qua Zalo (BR-30).
- **Tiền mặt (FR-ROOM-06):** nút ghi nhận tạo payment, ghi người nhận.
- **Kết nối ngân hàng tự ghép tiền (FR-ROOM-07, BR-38) – MVP-2:**
  - xác thực chữ ký;
  - lưu `bank_transactions` trước;
  - chống trùng theo mã giao dịch;
  - khoản không khớp vào hàng chờ, kèm gợi ý theo số tiền hoặc số điện thoại.
- **BR-12 đã bỏ:** tiền phòng **không** ghi vào sổ thu chi. Xem tiền phòng ở báo cáo tiền phòng (FR-REP-03).
- **Nhật ký:** ghi mọi thay đổi hóa đơn, thanh toán, tất toán.

## Trả phòng (FR-ROOM-09) – 5 bước
1. **Người làm thủ tục:** người đứng tên, người ở cùng, hoặc người được ủy quyền.
2. **Báo trước** (BR-36): có báo (ngày báo) hoặc không báo. Báo chưa đủ số ngày thì xử lý như không báo.
3. **Kiểm đồ đạc** (BR-31): đối chiếu ảnh lúc nhận và lúc trả; mỗi món chọn Như cũ / Hư hỏng / Mất.
   - Hư hỏng thì tính phí sửa; mất thì tính tiền đền, theo **giá trong bản cam kết đã ký** (BR-32). Lỗi có sẵn không tính.
   - Cần có người kiểm phía chủ nhà và người thuê xác nhận thì mới xác nhận trả phòng được.
4. **Chốt số cuối.**
5. **Tất toán:** số hoàn = cọc − phạt cọc − nợ kỳ cuối − đền đồ đạc − phí vệ sinh ± tiền phòng trả trước (BR-06, BR-26).
   - **Ở chưa đủ thời gian tối thiểu (BR-20):** mất toàn bộ cọc, không áp mức phạt. Nợ, đền, phí vệ sinh trả riêng, không trừ vào cọc. Hoàn tiền phòng trả trước hay không do chủ nhà quyết.
   - **Đủ thời gian và báo đủ ngày:** không phạt.
   - **Đủ thời gian nhưng báo trễ hoặc không báo (BR-24):** app đề xuất phạt 100%; có lý do chính đáng thì chủ nhà chọn 50% hoặc 20%, bắt buộc ghi lý do.
   - **Số hoàn âm (BR-25):** phần âm thành khoản người thuê còn nợ.
   - Thời gian ở tính theo tháng lịch từ ngày vào. Số ngày báo trước = ngày trả − ngày báo.
6. **Mọi quyết định khác đề xuất của app** đều bắt buộc ghi lý do và ghi nhật ký (BR-22).

## Giá đền đồ đạc (FR-ROOM-16..18, BR-32..34)
- **Tiền đền khi mất** = giá mua × max(mức giữ tối thiểu, 100% − hao mòn × số năm đã dùng), làm tròn xuống 1.000đ. **Đền khi hư** = phí sửa.
- **Quyền sửa:** chỉ chủ hộ được sửa. Người nhà, người thuê và quản trị chỉ xem.
- **Khóa giá:** lưu thay đổi xong, cả bảng **khóa 365 ngày**.
  - Trong thời gian khóa, máy chủ từ chối sửa các món đã có, kể cả với chủ hộ. Không có chức năng giảm giá riêng.
  - Được thêm món mới; món mới khóa chung, mở cùng ngày với cả bảng.
- **Giá đã ký là giá đã khóa:** giá mới mặc định chỉ áp cho người nhận phòng sau.
  - Muốn áp cho người đang ở thì gửi đề nghị; người thuê đồng ý mới áp.
  - Sau 7 ngày không trả lời thì giữ giá cũ.
- **Nhật ký thay đổi giá** không xóa được.

## Kiểm thử bắt buộc (NFR-08, lấy đúng số trong SRS mục 7)
- **Bảng số liệu kiểm thử tháng 11/2026:** 7 hóa đơn, tổng **22.231.000đ**; tròn từng dòng, nửa lên.
  - P3: 3.000.000 + 150 × 3.500 + 9 × 15.000 + 30.000 + 2.000 → **3.692.000đ**.
  - P2: 71 số × 3.500 = 248.500 → **249.000đ**.
- **Phòng người nhà** (P4) không sinh hóa đơn tiền phòng.
- **Tính theo ngày:**
  - Vào 16/1, tiền phòng 2.000.000đ → **1.032.258đ** (không làm tròn) hoặc 1.032.000đ (tròn từng dòng).
  - Vào ngày 10, trả ngày 25 cùng tháng → **15 ngày**.
- **Hóa đơn vào ở:** vào 20/12 thì hóa đơn vào ở có cọc + **774.194đ** (12 ngày).
- **Vào ở 1/3, chốt ngày 10:**
  - 1/3: thu cọc và tiền phòng tháng 3 đủ;
  - 10/3: không có hóa đơn;
  - 10/4: tiền phòng tháng 4 + điện nước từ 1/3 đến 10/4.
- **Hạn đóng 3 ngày:** gửi 10/4 thì hạn **13/4**.
- **Hóa đơn tổng:**
  - P3 nhận đúng **một** hóa đơn tổng mỗi tháng.
  - P8 "Gửi trước tiền phòng": tháng sau có một dòng điện nước gộp hai kỳ, theo đơn giá kỳ sau.
- **Tiền điện:**
  - Hóa đơn điện lực 1.000.000đ / 400 số → đơn giá bình quân 2.500đ.
  - Thu từ các phòng 900.000đ → chênh lệch **100.000đ**.
- **Lập trùng:** bấm lập hai lần → không nhân đôi.
- **Thu tiền:**
  - Ghi tiền mặt 1.000.000đ cho hóa đơn 2.790.000đ → Trả một phần, còn 1.790.000đ.
  - Trả thừa 50.000đ → số dư trừ vào tháng sau.
- **Trả phòng** (giả định trả ngày cuối tháng, tiền phòng tháng đó đã thu đủ):
  - Ở 10 tháng, báo đủ, cọc 2.800.000đ, nợ 422.000đ, phí vệ sinh 150.000đ → hoàn **2.228.000đ**.
  - Không báo, phạt 100% → trả thêm **572.000đ**.
  - Phạt 50% → hoàn **828.000đ**; không ghi lý do thì không xác nhận được.
  - Thêm máy lạnh hư 300.000đ → hoàn **1.928.000đ**.
  - P9 ở 4 tháng: cọc 2.200.000đ, nợ 275.000đ, phí 150.000đ → mất cọc, trả thêm **425.000đ**.
  - Trả trước tháng 3, trả phòng 20/3, hoàn theo ngày → dòng hoàn **−774.194đ**.
- **Giá đền:**
  - Máy lạnh 7.500.000đ, mua 2024, hao mòn 10%/năm, giữ tối thiểu 30% → **6.000.000đ** (năm 2026); mua 2017 → 2.250.000đ.
  - Đang khóa: sửa món cũ bị từ chối; người nhà sửa bị từ chối.

## Chưa chốt — để là cài đặt hoặc câu hỏi mở, không tự quyết
- Mức trần giá điện (BR-09).
- Giá xe từng loại của nhà mẫu.
- Đọc số từ ảnh và kết nối ngân hàng làm ở MVP-2.
