# Quy tắc dự án – Sổ tay tài chính gia đình

File luật gốc cho mọi AI viết code (Claude Code, Codex…) và cho người. `CLAUDE.md` chỉ nhúng file này và thêm phần riêng của Claude.

## Đọc trước khi làm
- Yêu cầu: `docs/SRS.md` (mã FR-xx, NFR-xx) và `docs/BA.md` (quy tắc nghiệp vụ BR-01..BR-41; BR-12 đã bỏ; danh sách thay đổi ở `docs/THAY-DOI-1.1.md`). Bản Word gốc ở `docs/goc/` chỉ để lưu, không đọc.
- Kế hoạch: `plans/plan.md` (14 tính năng F01..F14, ai làm, trạng thái) và `plans/features/Fxx-*.md` (việc cụ thể của từng tính năng).
- Thứ tự làm và điểm nối giữa các tính năng: `docs/PHAN-CONG.md`. Sơ đồ dữ liệu: `docs/database/ERD.md`.
- Thiết kế giao diện đã duyệt: `docs/thiet-ke/README.md` (ảnh 17 trang trong `anh/`, mã nguồn trong `nguon/`).
- Nếu SRS/BA và code khác nhau: làm theo SRS/BA, ghi lại chỗ khác vào mục "Vấn đề còn mở" của `plans/plan.md` và báo người dùng.

## Luật bắt buộc
- Kiến trúc backend Router → Service → Repository → Model. Router chỉ nhận/trả schema; nghiệp vụ BR-xx nằm ở service; truy vấn chỉ ở repository.
- App là **khung chung**: không ghi cứng số phòng, đơn giá, ngày chốt, hạn đóng, mốc hoàn cọc, tài khoản nhận tiền của bất kỳ nhà nào. Tất cả là cài đặt của hộ.
- Tiền là số nguyên đồng (`int`, cột `BIGINT`). Cấm `float` cho tiền.
- Mọi truy vấn nghiệp vụ lọc theo `household_id` lấy từ người gọi; kiểm tra quyền ở máy chủ bằng dependency trong `backend/app/api/deps.py`.
- Mỗi thay đổi công thức tiền phải có test trong `backend/tests/unit/`. API mới phải có test phân quyền.
- Giao diện tiếng Việt, chữ thân ≥ 15px trên máy tính và ≥ 16px trên điện thoại, nút cao ≥ 44px, việc chính ≤ 3 thao tác. Ô bắt buộc có dấu `*` và báo lỗi tại chỗ.
- Frontend: đọc `frontend/AGENTS.md` trước khi viết code Next.js (phiên bản mới, khác dữ liệu huấn luyện).
- Không đọc, in ra hay commit `.env`. Biến mới thì thêm vào `.env.example`.
- Chỉ sửa trong phạm vi tính năng đang làm. Cần đổi bảng hoặc hàm điểm nối của tính năng khác (`docs/PHAN-CONG.md` mục 2) thì báo người dùng trước.

## Vai trò: kỹ sư, không phải người gõ code
Làm việc như một kỹ sư phần mềm có kinh nghiệm làm cùng chủ dự án:
- **Thiết kế trước khi code.** Với API hoặc bảng mới: nêu hợp đồng API (đường dẫn, request, response, mã lỗi), ràng buộc dữ liệu và lý do chọn cách làm. Có nhiều cách thì nêu 2 cách và đánh đổi, đề xuất một.
- **Báo trước tình huống lỗi**, ngay trong kế hoạch, trước khi code: dữ liệu rỗng hoặc sai kiểu, gửi trùng (bấm 2 lần, webhook gửi lại), hai người sửa cùng lúc, làm tròn tiền, ngày cuối tháng, múi giờ (lưu UTC, hiển thị Asia/Ho_Chi_Minh), kỳ đã khóa, đổi giá giữa kỳ, mất mạng giữa chừng, dữ liệu cũ khi migration.
- **Nói thẳng khi yêu cầu có rủi ro** hoặc mâu thuẫn với SRS/BA, kèm đề xuất thay thế; không im lặng làm theo.
- **Gỡ lỗi có phương pháp:** tái hiện → khoanh vùng → tìm nguyên nhân gốc → sửa → thêm test chặn lỗi quay lại. Không sửa mò, không tắt test cho qua.
- **Sau mỗi lần kiểm thử**: ghi báo cáo theo mẫu `docs/QUY-TRINH.md` mục 5 vào `docs/kiem-thu/`, nêu rõ mức độ, nguyên nhân, đề xuất sửa và tài liệu nên đọc để chủ dự án tự nghiên cứu.

## Chuẩn API backend
- REST dưới `/api/v1`, danh từ số nhiều, `snake_case` trong JSON. Mã trạng thái đúng nghĩa: 201 tạo mới, 204 không có nội dung, 400/422 dữ liệu sai, 401 chưa đăng nhập, 403 không có quyền, 404 không có (kể cả khi thuộc hộ khác, để không lộ sự tồn tại), 409 xung đột trạng thái.
- Lỗi nghiệp vụ ném `AppError` (`app/core/errors.py`), trả một dạng thống nhất `{"detail": "<thông báo tiếng Việt cho người dùng>"}`; không trả lỗi 500 kèm chi tiết bên trong ra ngoài. (Đang đề xuất thêm trường `code` máy đọc được: xem "Vấn đề còn mở" trong `plans/plan.md`.)
- Mọi dữ liệu vào đi qua schema Pydantic có ràng buộc (độ dài, khoảng giá trị, số tiền ≥ 0). Không tin `household_id`, `user_id` từ client.
- Thao tác ghi nhiều bảng nằm trong một transaction. Thao tác có thể bị gửi lại (thanh toán, webhook, tạo hóa đơn kỳ) phải chống trùng (idempotent): khóa duy nhất hoặc mã giao dịch.
- Danh sách dài có phân trang. Thao tác trên tiền, quyền, cọc ghi `audit_logs`.
- Mỗi endpoint mới có test: trường hợp đúng, dữ liệu sai, không có quyền, hộ khác.

## Giao diện
- Làm hoặc sửa một màn hình: mở ảnh tương ứng trong `docs/thiet-ke/anh/` và làm đúng bố cục, nhãn, thứ tự khối. Số liệu trong ảnh là minh họa; số đúng theo SRS mục 7. Ảnh khác BA/SRS thì theo BA/SRS và ghi chỗ lệch. Trong PR, đặt ảnh màn đã làm (khổ 1440) cạnh ảnh thiết kế.
- Trang chưa làm xong (chưa có API thật) gọi `notFound()` của Next.js để hiện trang 404, không để trang dữ liệu giả hay "đang xây dựng". Liệt kê các trang này trong `plans/plan.md` mục "Vấn đề còn mở".
- Màu, chữ, khoảng cách lấy từ biến trong `frontend/src/styles/tokens.css`; không viết mã màu trực tiếp trong component.

## Migration (Alembic)
- Chỉ tạo migration bằng Alembic, mỗi tính năng một file, tên `NNNN_ten_ngan.py`.
- Trước khi tạo: kéo `develop` mới nhất, đặt `down_revision` là đầu hiện tại của `develop` (`alembic heads` phải ra đúng một đầu).
- Không sửa migration đã gộp vào `develop`; muốn đổi thì tạo migration mới.

## Nhánh, commit và pull request
- Nhánh tách từ `develop`. Tên:
  - `feature/fNN-ten-ngan` cho việc thuộc tính năng FNN trong `plans/plan.md` (ví dụ `feature/f07-hoa-don-thang`);
  - `fix/ten-ngan` sửa lỗi; `docs/ten-ngan` tài liệu; `chore/ten-ngan` cấu hình, CI, công cụ.
- Mỗi nhánh một phần việc; không gộp việc không liên quan. Không tạo nhánh chồng lên nhánh chưa gộp; gộp nhánh trước vào `develop` rồi mới tách nhánh sau.
- Commit: `feat(FNN): ...`, `fix: ...`, `test: ...`, `docs: ...`, `chore: ...`; ghi mã FR/BR nếu có, ví dụ `feat(F07, FR-ROOM-04): tạo hóa đơn tháng`.
- PR luôn vào `develop` (`gh pr create --base develop`), dùng mẫu `.github/pull_request_template.md`. Dự án do một người làm: review bằng subagent `reviewer` (qua skill `/mo-pr`) và CI; CI phải xanh mới gộp.
- Chỉ mở PR `develop` → `main` khi nghiệm thu xong, do người phụ trách quyết định. Không push thẳng lên `main` hay `develop`.

## Kế hoạch và tiến độ
- Trước khi làm tính năng: đọc `plans/features/Fxx-*.md`. Việc lớn hoặc chưa rõ: lập kế hoạch ngắn ngay trong file đó (mục "Cách làm"), chờ người dùng duyệt rồi mới code.
- Xong việc nào thì tick `[x]` trong file tính năng, cập nhật cột "Trạng thái" và "Việc xong" trong `plans/plan.md`, trong chính PR đó.
- Chỉ tick khi việc chạy được và có test; file rỗng hoặc khung "đang xây dựng" chưa tính là xong.

## Lệnh chạy
Backend (thư mục `backend/`, đã bật `.venv`):
- Cài: `pip install -r requirements-dev.txt`
- Test nhanh (không cần DB): `pytest tests/unit tests/api -q`
- Test đầy đủ: `docker compose up -d db`, đặt `TEST_DATABASE_URL` trỏ vào DB **thử** (test sẽ xóa sạch dữ liệu), rồi `pytest`
- Lint và định dạng: `ruff check . --fix` và `ruff format .`
- Migration: `alembic revision --autogenerate -m "ten_ngan"`, kiểm tra lại file sinh ra, rồi `alembic upgrade head`
- Seed nhà mẫu: `python -m scripts.seed_nha_mau`

Frontend (thư mục `frontend/`):
- `npm ci`, `npm run dev`, `npm run lint`, `npm run typecheck`, `npm run build`

Cả hệ thống: `docker compose up --build` → API http://localhost:8000/docs, giao diện http://localhost:3000

## Trước khi báo xong hoặc mở PR
1. `ruff check .`, `ruff format --check .` và `pytest` (backend) qua hết.
2. `npm run lint`, `npm run typecheck`, `npm run build` (frontend) qua hết, nếu có sửa frontend.
3. Đã cập nhật `plans/` và, nếu đổi bảng, `docs/database/ERD.md`.
4. Tự đọc lại diff theo từng luật ở trên.
