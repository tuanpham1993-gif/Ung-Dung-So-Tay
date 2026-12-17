# F07 – Hóa đơn tháng

| | |
|---|---|
| Người làm | Tuấn |
| Nhánh | `feature/f07-hoa-don-thang` (tách từ `develop`, PR vào `develop`) |
| Đợt | 3 (xem `docs/PHAN-CONG.md` mục 3) |
| Trạng thái | Đang làm |
| Yêu cầu | FR-ROOM-01, 03, 04, 11 |
| Quy tắc nghiệp vụ | BR-01, BR-03, BR-04, BR-08, BR-14, BR-15, BR-21 |
| Skill gợi ý | sotay-room-billing, sotay-database-schema |

## Mục tiêu
Nhập chỉ số, tạo hóa đơn cho mọi phòng cho thuê của kỳ, xem trước rồi gửi; tính đúng theo ngày, đồng hồ chung, hóa đơn điện lực, giá xe theo loại.

## Công việc
Người làm tính năng tự tick trong PR của mình.

### Database
- [x] Migration: meter_readings, utility_bills, invoices, invoice_lines (0004)

### Backend
- [x] FR-ROOM-01 danh sách phòng theo lầu, trạng thái thu tiền của kỳ, tổng phải thu/đã thu/còn nợ (`GET /billing/periods/{y}/{m}/collection`, làm cùng F08)
- [x] FR-ROOM-03 nhập chỉ số theo đồng hồ, kiểm tra BR-01
- [x] FR-ROOM-11 hóa đơn điện lực: đơn giá bình quân (BR-14)
- [x] Chênh lệch điện (BR-21)
- [x] FR-ROOM-04 công thức tính tiền, tính theo ngày (BR-15), xem trước, gửi; bản điều chỉnh (BR-03); hóa đơn vào ở (thu trước)
- [x] `billing_service.get_outstanding_by_tenancy(tenancy_id)` (điểm nối cho tính năng khác)
- [x] `billing_service.create_final_invoice` + API `final-invoice`: chỉ số ghi ngày trả phòng, phí cố định đến ngày trả trừ phần đã thu trước
- [x] Hóa đơn lưu ảnh chụp giá tại thời điểm lập

### Frontend
- [x] Màn nhập chỉ số /chu-nha/chi-so
- [x] Màn tạo, xem trước, gửi hóa đơn /chu-nha/hoa-don

### Test
- [x] Unit test công thức: P3 ra 3.692.000đ
- [x] Unit test tính theo ngày: vào ngày 16 tháng 31 ngày, phòng 2.000.000đ ra 1.032.258đ
- [x] Unit test đơn giá bình quân: 1.000.000đ cho 400 số ra 2.500đ, 92 số ra 230.000đ
- [x] Unit test chênh lệch điện 100.000đ; giá xe theo loại; đồng hồ chung

## Điểm nối với tính năng khác
Dùng từ tính năng khác: `tenancy_service.get_active_tenancy`, `get_tenancy_for_period`; model F02.

## Tiêu chí nghiệm thu (SRS mục 7)
- [x] Hóa đơn mẫu của P3 ra đúng 3.692.000đ
- [x] Người thuê vào ở ngày 16 của tháng có 31 ngày, tiền phòng 2.000.000đ: ra 1.032.258đ (không làm tròn)
- [x] Hóa đơn điện lực 1.000.000đ cho 400 số: đơn giá bình quân 2.500đ; phòng dùng 92 số ra 230.000đ
- [x] Phòng có 1 xe tay ga và 1 xe số tính đúng theo giá từng loại do hộ đặt
- [x] Hóa đơn điện lực 1.000.000đ, tổng điện thu từ các phòng 900.000đ: hiển thị chênh lệch 100.000đ
- [ ] Tạo hóa đơn cho 10 phòng dưới 3 giây (NFR-01)

## Quy ước và cách làm phần 1–3 (đã duyệt 16/12/2026)
Chia 3 PR: (1) dữ liệu, chỉ số, hóa đơn điện lực; (2) tính và lập hóa đơn, `create_final_invoice`, F03 phần 2; (3) giao diện.

Quy ước đã chốt với chủ dự án:
- Kỳ (year, month) chạy từ ngày chốt của tháng đó đến trước ngày chốt tháng sau, theo `households.closing_day`
  (nhà anh Tuấn chốt ngày 3: kỳ 12/2026 = 03/12 → 02/01). "Số ngày của kỳ" khi tính theo ngày (BR-15) là số ngày của khoảng này.
  Khác ví dụ BA mục 5.6 (dùng tháng lịch); với hộ chốt ngày 1 thì hai cách trùng nhau.
- Kiểu thu trước (`collect_mode = prepaid`): vào ở thu tiền phòng đến hết kỳ (tính theo ngày) bằng hóa đơn `move_in`;
  hóa đơn kỳ = tiền phòng kỳ sắp tới + điện nước kỳ vừa dùng. Kiểu thu cuối kỳ: tiền phòng và điện nước cùng kỳ.
- Kiểu thu trước: wifi, rác, giữ xe cũng thu trước cùng tiền phòng; chỉ điện nước thu sau (giả định, chờ xác nhận).
- BR-21 mới hiển thị chênh lệch; chế độ "chia thêm cho các phòng theo số điện" chưa làm.
- Trả phòng giữa kỳ: ngày trả phòng chốt luôn chỉ số điện nước (meter_readings.kind = move_out); người ở sau trong cùng kỳ chỉ trả từ số này. Đồng hồ chung chưa tính phần của người trả phòng.
- Thay đồng hồ (BR-01): số dùng = (chỉ số cuối đồng hồ cũ − chỉ số cũ) + (chỉ số mới − chỉ số đầu đồng hồ mới).

### Chỉnh theo sổ thu tiền thật của nhà anh Tuấn (chốt 16/12/2026)
- Kiểu thu trước: **chỉ tiền phòng** thu trước (kỳ sau); wifi, rác, xe và các phí cố định khác thu sau cùng điện nước của kỳ vừa ở (đúng BA mục 5.6 "tiền phòng thu trước và điện nước thu sau").
- Hóa đơn vào ở: thu ngay **một tháng tiền phòng tính từ ngày vào** (vào 9/3 thì trả 9/3 → 9/4). Lần thu đầu sau đó chỉ thu tiền phòng những ngày còn lại của kỳ sau (10/4 → 30/4 = 21 ngày), dựa vào dòng tiền phòng đã thu (`meta.rent`, `meta.to`).
- Làm tròn thêm lựa chọn `line_thousand`: làm tròn **từng dòng** đến 1.000đ, nửa lên (migration 0006). Hai lựa chọn cũ giữ nguyên.

## Ghi chú
Tiền là int/BIGINT, cấm float. Mỗi thay đổi công thức phải có test.

## Cách làm
FR-ROOM-01: danh sách phòng theo lầu, trạng thái thu tiền của kỳ, tổng đã thu / phải thu. **Chờ duyệt (17/12/2026).**

Nhánh: `feature/f07-danh-sach-phong`, tách từ `develop`. Không đổi bảng, không migration, không đổi hàm điểm nối.
Phụ thuộc F02, F03, F07 (phần 1–3) đã có. F08 chưa làm nên `paid_amount` đang luôn là 0.

### Hợp đồng API
`GET /api/v1/billing/periods/{year}/{month}/collection`, quyền: `require_household_member`.

```json
{
  "year": 2026, "month": 11, "start_date": "2026-11-03", "end_date": "2026-12-02",
  "total_due": 0, "total_paid": 0, "total_draft": 0,
  "rooms": [{
    "room_id": 1, "room_code": "P1", "building_name": null, "floor_id": 1, "floor_name": "Lầu 1",
    "tenant_name": "Khách P1", "status": "sent",
    "due": 0, "paid": 0, "draft": 0, "final_total": null, "due_date": "2026-12-10"
  }]
}
```
Mã lỗi: 401 chưa đăng nhập; 403 không thuộc hộ; 409 hộ chưa cài ngày chốt; 422 kỳ không hợp lệ.
Không phân trang: số phòng của một hộ nhỏ. API chỉ đọc, không tạo dòng `billing_periods`.

### Quy tắc
- `due`, `paid`: cộng hóa đơn đã gửi của kỳ (`monthly`, `move_in`, `adjustment`), số nguyên đồng.
- `draft`: hóa đơn Nháp, hiện riêng, không tính vào phải thu.
- Hóa đơn cuối kỳ (`final`) đã tất toán bằng cọc khi trả phòng: hiện riêng ở `final_total`, không cộng vào phải thu.
- `status`, xét theo thứ tự: `overdue` (BR-04) → `partially_paid` → `sent` → `draft` → `paid` → `no_invoice`;
  phòng không có hóa đơn và không có người thuê: `vacant`; phòng không cho thuê: `not_rental` (BR-08).

### Hai cách làm
1. **API tổng hợp riêng (chọn):** máy chủ tính trạng thái và tổng tiền, số truy vấn cố định, test được.
2. Giao diện tự ghép từ API phòng, lượt thuê, hóa đơn: không thêm API, nhưng công thức tiền nằm ở trình duyệt.

### File
- `backend/app/routers/billing.py`: endpoint mới.
- `backend/app/schemas/billing.py`: `CollectionOut`, `RoomCollectionRow`.
- `backend/app/services/billing_service.py`: `collection_overview`; `billing_calculator.py`: hàm thuần gộp trạng thái.
- `backend/app/repositories/billing_repository.py`: truy vấn lầu, dãy.
- `frontend/src/features/billing/api.ts`, `components/CollectionScreen.tsx`.
- `frontend/src/app/chu-nha/thanh-toan/page.tsx`: thay trang 404 bằng màn danh sách (F08 thêm QR, nút Đã thu vào đây).
- `frontend/src/app/chu-nha/cho-thue/page.tsx`: thêm lối vào "Tình hình thu tiền".

### Tình huống lỗi
- Chưa lập hóa đơn hoặc chưa có phòng: danh sách vẫn hiện, tổng 0, không lỗi.
- Một phòng đổi người trong kỳ: gộp một dòng, tên là người ở muộn nhất.
- Bản điều chỉnh âm: trừ vào `due`.
- Quá hạn tính theo ngày Việt Nam; đúng ngày hạn thì chưa quá hạn.
- Đang xem thì người khác gửi hóa đơn: số liệu cập nhật khi tải lại.
- Mất mạng: hiện thông báo và nút "Thử lại".

### Test
- Unit: thứ tự trạng thái, ngày hạn, điều chỉnh âm, hóa đơn cuối kỳ không cộng vào phải thu.
- API/integration: đúng tổng trên nhà mẫu; trước và sau khi gửi; 401; 403; hộ khác không thấy dữ liệu; 409; 422; GET không tạo kỳ.
- NFR-01 (10 phòng dưới 3 giây) đã có trong `tests/integration/test_hoa_don_thang.py`; tick khi CI qua.

### Các bước
1. Hàm gộp trạng thái và unit test.
2. Schema, repository, service, router và test API.
3. Màn hình; `npm run lint`, `typecheck`, `build`.
4. Cập nhật `plans/`, `/kiem-thu`, `/mo-pr`.

### Câu hỏi cần chốt
1. Hóa đơn cuối kỳ để ngoài tổng phải thu như trên có đúng không? Nếu người trả phòng còn thiếu tiền sau khi trừ cọc thì tổng này chưa gồm khoản đó.
2. Đặt màn hình ở `/chu-nha/thanh-toan` (đề xuất), hay gộp vào "Phòng và người thuê"?

## Cách làm – chuyển hóa đơn sang bản 1.1 (anh Tuấn duyệt 17/12/2026)

### Tiến độ
- [x] PR 1 `feature/f07-thang-lich`: tháng lịch, hạn đóng theo số ngày sau khi gửi, migration `0010`, cài đặt hộ, hóa đơn tháng M = phòng tháng M + phí tháng M−1 + điện nước tháng M, hóa đơn cuối không tính ngày trả.
- [ ] PR 2 `feature/f07-hoa-don-tong`
- [ ] PR 3 `feature/f07-giao-dien-1-1`

**Làm sớm trong PR 1** (bỏ `collect_mode` thì phải làm luôn): công thức `generate`, hóa đơn vào ở tính tới hết tháng, hóa đơn cuối thu cả phí tháng trước, không tính ngày trả.

**PR 2 phải làm nốt:**
- Hóa đơn vào ở thêm dòng cọc.
- Chụp chỉ số lúc vào ở; lần chốt trong tháng vào ở không thu điện nước (hiện vẫn thu). Đây cũng là chỗ để người mới không trả điện của người cũ khi trả phòng sau ngày chốt.
- Trả phòng khi hóa đơn tháng còn nháp: tự hủy nháp (hiện nháp vẫn nằm lại, gửi nhầm sẽ thu hai lần).
- Gửi trước tiền phòng, hủy nháp, `public_token`, chặn gửi khi thiếu số theo thông báo mới.
Căn cứ: BA 1.1 (BR-03, BR-04, BR-11, BR-15, BR-18, BR-27), SRS 1.1 (FR-ROOM-02, 03, 04, 09; mục 7), `docs/THAY-DOI-1.1.md` mục 4.
Việc này **thay** các quy ước "Kỳ chạy theo ngày chốt" và "Kiểu thu trước/cuối kỳ" ở mục "Quy ước và cách làm phần 1–3" phía trên. Hai mục đó giữ lại làm lịch sử.
Kế hoạch FR-ROOM-01 ở mục trước **bỏ**: PR 27 (F08 thu tiền mặt) đã làm. Sau khi PR 27 gộp, chỉ cần rà màn thu tiền theo tháng lịch trong PR 1.

**Chủ dự án chốt 17/12/2026:**
- Phí wifi, rác, giữ xe **thu sau** cùng điện nước (BA 5.6 đã sửa). Hóa đơn tháng M = tiền phòng tháng M + phí cố định tháng M−1 + điện nước lần chốt trong tháng M.
- Được xóa và nạp lại dữ liệu mẫu trên máy dev nếu migration không gán lại được.
- Trả phòng khi hóa đơn tháng còn nháp: tự hủy nháp, dồn sang hóa đơn cuối.

**Điều chỉnh so với bảng và các bước bên dưới** (chỗ nào khác thì theo đây):
- Migration là **`0010`**, `down_revision` = `0009_thu_tien` (PR 27 đã dùng `0009`); chỉ tạo sau khi PR 27 gộp.
- Migration thêm `households.prepaid_refund_mode` (`refund_by_days` / `no_refund`): code chưa có cột này. Ô cài đặt nằm ở `StepCycle`.
- `move_in_invoice`: chỉ cọc + tiền phòng của tháng vào ở, không có phí cố định.
- `ensure_monthly_drafts`: tiền phòng tháng M + phí cố định tháng M−1 (tính theo ngày ở của tháng M−1). Lượt thuê vào trong tháng M chưa có hóa đơn tháng.
- `build_final_invoice`: cộng cả phí cố định chưa thu (tháng trước và tháng trả phòng, theo ngày ở).
- "Gửi trước tiền phòng": gồm tiền phòng tháng M và phí cố định tháng M−1; chỉ điện nước lùi sang lần sau.
- Chống lập trùng theo **lượt thuê** + tháng + loại; index `monthly` đổi từ phòng–tháng sang lượt thuê–tháng.
- Test vào ở 1/3, chốt ngày 10: hóa đơn 10/4 = tiền phòng tháng 4 + phí cố định tháng 3 + điện nước 1/3–10/4.

### Code đang lệch bản 1.1 ở đâu
| Chỗ | Code hiện tại | Bản 1.1 |
|---|---|---|
| `billing_calculator.period_bounds` | Kỳ từ ngày chốt tới trước ngày chốt tháng sau | Tháng lịch cho tiền phòng và phí cố định; ngày chốt chỉ dùng cho điện nước |
| `households.collect_mode` | Thu trước / thu cuối kỳ | Bỏ. Luôn thu trước tiền phòng và phí cố định, thu sau điện nước |
| `households.due_day` | Ngày trong tháng | `due_days`: số ngày sau khi gửi (nhà mẫu 3) |
| `households.rounding` | `none` / `thousand` / `line_thousand` | `none` / `total` / `line`, nửa lên (đổi tên, cách tính giữ nguyên) |
| `households.closing_day` | Hỏi ở bước thiết lập nhà | Ghi ở lần chốt số đầu tiên (BR-27) |
| `move_in_invoice` | Chỉ hộ thu trước; không có cọc; tiền phòng một tháng tính từ ngày vào | Mọi hộ; cọc + tiền phòng + phí cố định của **tháng vào ở**, tính theo ngày |
| `generate` | Kỳ P: tiền phòng kỳ sau + điện nước kỳ P | Tháng M: tiền phòng + phí cố định tháng M; điện nước của lần chốt trong tháng M tự thêm vào cùng hóa đơn |
| Chỉ số lúc vào ở | Không có loại riêng | Chụp đồng hồ lúc nhận phòng (`kind = move_in`); lần chốt trong tháng vào ở không thu điện nước |
| Phòng thiếu số | Hóa đơn có cảnh báo, chờ | Chờ số, hoặc "Gửi trước tiền phòng"; lần sau một dòng gộp hai kỳ theo đơn giá kỳ sau |
| `INVOICE_STATUSES` | Không có hủy | Thêm `cancelled` cho nháp |
| Hạn đóng | Tính lúc lập | Tính lúc gửi: ngày gửi + `due_days` |
| Phí wifi, rác, xe | Thu sau cùng điện nước (chỉnh theo sổ thật 16/12) | Thu trước cùng tiền phòng (BA 5.6). **Xem câu hỏi 1** |

### Chia 3 PR, mỗi PR một nhánh tách từ `develop`
1. `feature/f07-thang-lich`: migration, cài đặt hộ, công thức, bước thiết lập nhà.
2. `feature/f07-hoa-don-tong`: hóa đơn vào ở, hóa đơn tổng, gửi trước tiền phòng, hủy nháp, hóa đơn cuối.
3. `feature/f07-giao-dien-1-1`: màn chỉ số và màn hóa đơn.

Chỉ bắt đầu PR 1 sau khi `docs/ba-srs-1.1` đã gộp vào `develop`.

### Migration 0009 `ban_1_1_hoa_don`
- **`households`**
  - Thêm `due_days SMALLINT NULL CHECK (due_days BETWEEN 0 AND 60)`. Dữ liệu cũ: để NULL, chủ hộ nhập lại; seed nhà mẫu đặt 3.
  - Bỏ `due_day`, `collect_mode`. Đổi giá trị `rounding`: `thousand` → `total`, `line_thousand` → `line`; sửa CHECK.
- **`billing_periods`:** tính lại `start_date` = ngày 1, `end_date` = ngày cuối tháng, cho mọi dòng.
- **`meter_readings`**
  - Thêm loại `move_in` vào CHECK `kind`, kèm `tenancy_id`.
  - Thêm `skipped_by_invoice_id` (FK invoices, NULL): đánh dấu lần chốt mà phòng đã "Gửi trước tiền phòng".
  - `period_id` của chỉ số chốt = tháng chứa `read_on`. Migration gán lại theo `read_on`.
- **`invoices`**
  - Thêm `cancelled` vào CHECK `status`.
  - Thêm `public_token VARCHAR(43) UNIQUE NULL` (dùng ở F08/F09; tạo lúc gửi) và `meter_deferred BOOLEAN DEFAULT false` (hóa đơn gửi trước, chưa có điện nước).
  - Các index duy nhất (monthly theo phòng–tháng; move_in và final theo lượt thuê) giữ nguyên, nhưng **bỏ qua hóa đơn đã hủy** (thêm `AND status <> 'cancelled'` vào điều kiện).
- `downgrade()`: đưa về như cũ, map `total`/`line` ngược lại, `collect_mode` = `postpaid`.
- Không gỡ `birth_date`/`gender` ở đây; việc đó thuộc F01.

### Công thức thuần
Hai file: `billing_calculator.py` và `invoice_builder.py`.
- `month_bounds(year, month)` thay `period_bounds`.
- `closing_date(year, month, closing_day)`: ngày 29–31 gặp tháng ngắn thì lấy ngày cuối tháng.
- `prorate(amount, days, days_in_month)`: số ngày của **tháng lịch**.
- `round_amount(mode, lines)` gom ba cách làm tròn vào một chỗ, nửa lên.
- `utility_line(prev, cur, unit_price, periods)`: một dòng điện nước, có thể gộp hai kỳ.
  - Nhãn: "Điện 10/3–10/5".
  - `meta = {from_reading_id, to_reading_id, from, to}`, để biết lần sau tính tiếp từ đâu.

### Service (`billing_service.py`)
- **`move_in_invoice(tenancy)`**
  - Dòng cọc (không phải khoản phí, `fee_template_id = NULL`, nhãn "Tiền cọc").
  - Tiền phòng và phí cố định từ ngày vào tới hết tháng, tính theo ngày nếu khoản đó bật `prorate`.
  - Hạn đóng = ngày vào ở.
  - Bỏ chặn `collect_mode`.
- **`ensure_monthly_drafts(year, month)`**
  - Mỗi phòng cho thuê có người ở trong tháng M, và không vào ở trong chính tháng M, có một hóa đơn nháp gồm tiền phòng và phí cố định tháng M.
  - Gọi khi mở màn Hóa đơn hoặc màn Chỉ số. Gọi lại không sinh trùng.
- **`apply_readings(year, month)`**
  - Sau khi lưu chỉ số của lần chốt trong tháng M, thêm hoặc cập nhật dòng điện nước vào nháp của từng phòng.
  - Số cũ = chỉ số cuối đã thu gần nhất (`meta.to_reading_id`), không có thì lấy chỉ số lúc vào ở.
  - Lần chốt trong tháng vào ở: không tạo dòng, vì phòng không có hóa đơn tháng đó.
  - Đơn giá lấy ở ngày chốt (BR-17), nên gộp hai kỳ thì tự dùng giá kỳ sau.
  - Thay `generate` cũ. Giữ endpoint `generate` làm tên gọi khác (= ensure + apply), để giao diện cũ không gãy.
- **`send(invoice_id)`**
  - Phòng còn thiếu chỉ số thì chặn (409, "Phòng chưa có chỉ số").
  - Đặt `due_date` = ngày gửi + `due_days`, tạo `public_token`.
- **`send_rent_only(invoice_id)`:** nút "Gửi trước tiền phòng". Gửi hóa đơn không có điện nước, đặt `meter_deferred`, ghi nhật ký kèm lý do (không bắt buộc).
- **`cancel(invoice_id)`:** chỉ hủy được nháp; ghi nhật ký.
- **`build_final_invoice`**
  - Điện nước từ chỉ số cuối đã thu tới chỉ số trả phòng (gồm cả phần chưa thu do gửi trước).
  - Tiền phòng của tháng trả phòng đã thu trước: dòng hoàn theo ngày khi hộ đặt `refund_by_days`; quyết định cuối ở bước tất toán (F03).
  - Ngày trả phòng không tính.
- **Bỏ:** `_rent_paid_until`, `_next_period` và các nhánh `prepaid`/`postpaid`.

### Thiết lập nhà và cài đặt
- `schemas/households.py`, `households_service.py`: bỏ `collect_mode`, `due_day`; thêm `due_days`; `rounding` 3 giá trị mới.
- `frontend/src/features/setup/components/StepCycle.tsx`:
  - bỏ câu hỏi "kiểu thu" và "ngày chốt";
  - hỏi "Hạn đóng: mấy ngày sau khi gửi hóa đơn" (mặc định 3) và cách làm tròn.
- `scripts/seed_nha_mau.py`, `scripts/nap_nha.py`: sửa theo trường mới. Số liệu đầy đủ của bảng kiểm thử SRS mục 7 làm ở F06.

### Giao diện (PR 3)
- **`/chu-nha/chi-so`**
  - Lần chốt đầu hỏi ngày chốt rồi lưu vào hộ.
  - Mỗi đồng hồ hiện "Số cũ", lấy từ lần đã thu gần nhất; phòng gộp hai kỳ có nhãn "Gộp 2 kỳ".
- **`/chu-nha/hoa-don`**
  - Mỗi phòng một hóa đơn tổng.
  - Phòng thiếu số có hai nút: "Chờ số" và "Gửi trước tiền phòng".
  - Nháp có nút "Hủy"; sau khi gửi hiện hạn đóng.
- Chữ ≥ 15px; không emoji; màu trạng thái theo bảng chung.

### Tình huống lỗi đã tính
- **Hộ chưa có ngày chốt:** vẫn tạo nháp tiền phòng; màn chỉ số hỏi ngày chốt trước.
- **Sửa chỉ số sau khi đã gửi:** không đổi hóa đơn đã gửi; phải lập bản điều chỉnh (BR-03), như hiện nay.
- **Gửi trước tiền phòng, sau đó mới nhập số của lần chốt đó:**
  - số vẫn lưu, nhưng không tạo dòng vì hóa đơn đã gửi;
  - lần chốt sau gộp từ chỉ số đã thu cuối cùng, nên không mất và không thu hai lần.
- **Đổi giá điện giữa hai kỳ:** dòng gộp dùng giá kỳ sau, đúng quyết định 1.1; nhãn ghi rõ khoảng ngày.
- **Trả phòng khi hóa đơn tháng còn nháp:** hủy nháp tháng đó và chuyển mọi khoản sang hóa đơn cuối. Chặn trả phòng nếu hóa đơn tháng đã gửi mà còn nợ? Không chặn; nợ cộng vào tất toán (`get_outstanding_by_tenancy`).
- **Hai lần chốt trong cùng tháng** (đổi ngày chốt): ràng buộc duy nhất chặn, báo "Tháng này đã chốt"; đổi ngày chốt có hiệu lực từ tháng sau.
- **Dữ liệu cũ trên máy dev:** chỉ số theo kỳ cũ có thể dồn hai lần chốt vào cùng một tháng, làm migration lỗi khi gán lại. Khi đó migration dừng và báo rõ phòng nào. Đề xuất: nạp lại dữ liệu mẫu, vì app chưa có dữ liệu thật. **Xem câu hỏi 2.**

### Test
**Unit:**
- `month_bounds`;
- `closing_date` ngày 31 gặp tháng 2;
- `prorate` theo tháng lịch: vào 16/1 ra 1.032.258đ; vào 20/12 ra 774.194đ;
- vào ngày 10, trả ngày 25 ra 15 ngày;
- 3 cách làm tròn, nửa lên (71 × 3.500 = 248.500 → 249.000);
- dòng gộp hai kỳ theo giá kỳ sau.

**Integration (Postgres):**
- P3 tháng 11/2026 ra 3.692.000đ, đúng **một** hóa đơn tổng.
- Bảng SRS mục 7: 7 hóa đơn, tổng 22.231.000đ; P4 người nhà, P10 trống không có hóa đơn. Cần seed F06; trước đó dựng dữ liệu trong test.
- Vào 1/3, chốt ngày 10:
  - 1/3: hóa đơn vào ở có cọc + tiền phòng tháng 3;
  - 10/3: không có hóa đơn;
  - 10/4: tiền phòng tháng 4 + điện nước 1/3–10/4.
- Hạn đóng 3 ngày: gửi 10/4 thì hạn 13/4. Quá hạn tính đúng 14/4.
- P8 gửi trước tiền phòng 10/3 → 10/4 có một dòng gộp 10/2–10/4. Trả phòng 31/3 → phần chưa thu vào hóa đơn cuối.
- Gửi khi thiếu số → 409. Hủy nháp được; hủy hóa đơn đã gửi → 409. Lập lại sau khi hủy không lỗi.
- Gọi `generate` hai lần không nhân đôi. Hộ khác không thấy dữ liệu (403/404).
- Sửa các test đang dùng `collect_mode`/`due_day`/`closing_day` (15 file backend).
- NFR-01: 10 phòng dưới 3 giây.

**Frontend:** `npm run lint`, `typecheck`, `build`; xem thử trên máy tính.

### Các bước
1. PR 1:
   - viết unit test công thức mới (để test lỗi trước);
   - sửa công thức;
   - migration 0009 chạy lên/xuống trên DB trống và DB có dữ liệu mẫu;
   - sửa schema, service hộ, `StepCycle`, seed;
   - sửa test cũ.
2. PR 2: service hóa đơn theo thứ tự vào ở → nháp tháng → thêm điện nước → gửi / gửi trước / hủy → hóa đơn cuối, kèm test integration ở trên.
3. PR 3: hai màn hình.
4. Mỗi PR chạy quy trình kiểm thử 7 bước (trên 5 lần); cập nhật `plans/`; `/kiem-thu`, `/mo-pr`.

### Câu hỏi cần chốt trước khi code
1. **Phí wifi, rác, giữ xe** thu trước cùng tiền phòng như BA 1.1 ghi, hay giữ như sổ thật 16/12 (chỉ tiền phòng thu trước, phí khác thu sau cùng điện nước)? Kế hoạch đang theo BA 1.1.
2. **Dữ liệu trên máy dev** nếu migration không gán lại được: cho phép xóa và nạp lại dữ liệu mẫu?
3. **Trả phòng khi hóa đơn tháng còn nháp:** tự hủy nháp và dồn sang hóa đơn cuối như trên?
