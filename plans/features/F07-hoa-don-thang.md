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
- [x] Tạo hóa đơn cho 10 phòng dưới 3 giây (NFR-01): `assert elapsed < 3` trong `test_nghiem_thu_hoa_don_P3_ra_3692000`

## Quy ước và cách làm phần 1–3 (đã duyệt 16/12/2026) – ĐÃ THAY THẾ bởi bản 1.1

> Mục này và mục "Chỉnh theo sổ thu tiền thật" bên dưới là quy ước bản 1.0 (kỳ theo ngày chốt, kiểu thu trước/sau `collect_mode`, `line_thousand`). Bản 1.1 bỏ các quy ước đó: kỳ là tháng lịch, tiền phòng luôn thu trước, điện nước thu sau, hóa đơn tổng. Xem mục "Cách làm – chuyển hóa đơn sang bản 1.1" ở cuối file và `docs/THAY-DOI-1.1.md`.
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
- [x] PR 2 `feature/f07-hoa-don-tong`: chỉ số lúc nhận phòng (`move-in-meters`, `move-in-readings`), tiền cọc trên hóa đơn vào ở (bấm lập trong tháng vào ở thì ra hóa đơn vào ở), tháng vào ở không thu điện nước đồng hồ riêng, điện nước tính từ số đã thu tới, gửi trước tiền phòng, hủy nháp, chặn gửi nháp đã cũ, chỉ khóa chỉ số đã gửi.
- [x] PR 3 `feature/f07-giao-dien-nhan-phong`: ô ghi số lúc nhận phòng, màn hóa đơn theo ảnh 07-HoaDon (Hủy, Gửi trước tiền phòng), kỳ mặc định là tháng này.
- [x] PR 4 `feature/f07-menu-trai`: menu trái cố định ở khu chủ nhà (máy tính từ 64rem; điện thoại giữ thanh đầu trang). Chỉ liệt kê trang đã có thật; Sổ thu chi, Báo cáo, Giá đền đồ đạc thêm khi trang làm xong. Đăng xuất và nút hiệu ứng chuyển vào ô người dùng; chuông thông báo chưa có (trang 404).
- [x] PR 5 `feature/f07-man-chi-so`: màn chỉ số theo ảnh 05-ChiSo (thẻ theo phòng, nhập tay cả bảng), ô hóa đơn điện lực chuyển sang trang chỉ số, đổi ngày chốt (BR-27): chưa gửi hóa đơn kỳ này thì đổi ngay; đã gửi thì ghi đề nghị, chủ nhà xác nhận từ kỳ sau (migration `0011`, `POST /households/current/closing-day/confirm|cancel`).

**Làm sớm trong PR 1** (bỏ `collect_mode` thì phải làm luôn): công thức `generate`, hóa đơn vào ở tính tới hết tháng, hóa đơn cuối thu cả phí tháng trước, không tính ngày trả.

**Chỗ lệch ảnh thiết kế (chủ dự án đã đồng ý làm sau):** chưa có VietQR (F08), gửi Zalo (F10), chụp ảnh đọc số (MVP-2), kiểm đồ đạc và cam kết (F03). Form nhận người nằm trong thẻ phòng, chưa phải trang riêng; chưa có thời hạn ở và giá phòng; số điện thoại vẫn không bắt buộc. Bảng hóa đơn chưa có ô chọn từng dòng. Màn chỉ số: chưa có tab "Ảnh người thuê gửi" và nhắc qua Zalo (MVP-2), chưa có chip "cần duyệt"; chip đếm theo nhóm (phòng hoặc "Dùng chung").

**Còn mở:** đồng hồ dùng chung vẫn chia theo số của cả tháng, kể cả tháng người thuê mới vào.
