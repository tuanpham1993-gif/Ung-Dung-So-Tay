# Quy tắc dự án cho Claude

Dự án: Sổ tay tài chính gia đình. Đọc file SRS và BA trong `docs/` (quy tắc BR-01..BR-22) trước khi làm.

## Skill theo phần việc
- Bảng, model, migration → skill `sotay-database-schema`
- Đăng nhập, tài khoản, phân quyền → skill `sotay-auth-permission`
- Thiết lập nhà, hóa đơn, thanh toán, trả phòng, hoàn cọc → skill `sotay-room-billing`

## Luật bắt buộc
- Kiến trúc Router → Service → Repository → Model. Không viết truy vấn trong router.
- App là **khung chung**: không ghi cứng số phòng, đơn giá, ngày chốt, mốc hoàn cọc của bất kỳ nhà nào.
- Tiền là số nguyên đồng (`int`, cột `BIGINT`). Cấm `float` cho tiền.
- Mọi truy vấn nghiệp vụ lọc theo `household_id` lấy từ người gọi; kiểm tra quyền ở máy chủ.
- Migration chỉ bằng Alembic; không sửa migration đã gộp vào `main`.
- Mỗi thay đổi công thức tiền phải có test trong `backend/tests/unit/`.
- Giao diện tiếng Việt, chữ thân ≥ 16px, nút cao ≥ 44px, việc chính ≤ 3 thao tác.

## Kế hoạch theo tính năng
- Kế hoạch nằm trong `plans/`: `plans/plan.md` (tổng quan 14 tính năng) và `plans/features/Fxx-*.md` (công việc từng tính năng).
- Trước khi làm một tính năng, đọc file `plans/features/Fxx-*.md` tương ứng.
- Làm xong việc nào thì tick `[x]` trong PR của chính việc đó và cập nhật trạng thái trong `plans/plan.md`.

## Nhánh và pull request
- Mỗi tính năng, mỗi phần việc một nhánh riêng, tách từ `develop`, tên `feature/fNN-ten-ngan` theo mã trong `plans/plan.md` (ví dụ `feature/f02-thiet-lap-nha`). Việc ngoài danh sách tính năng dùng `docs/...`, `fix/...`. Không gộp nhiều phần việc không liên quan vào một nhánh.
- Nhánh tính năng mở PR vào `develop`, **không** vào `main`.
- Chỉ mở PR từ `develop` vào `main` sau khi nghiệm thu xong mọi thứ, và do người phụ trách quyết định.
- Khi tạo PR bằng `gh pr create`, luôn đặt `--base develop`.
