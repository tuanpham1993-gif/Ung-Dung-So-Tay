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

## Nhánh và pull request
- Làm tính năng nào, phần nào thì tạo nhánh riêng cho phần đó từ `develop`, đặt tên theo mã yêu cầu hoặc tên phần việc (ví dụ `feature/fr-auth-05-khoa-tai-khoan`). Không gộp nhiều phần việc không liên quan vào một nhánh.
- Nhánh tính năng mở PR vào `develop`, **không** vào `main`.
- Chỉ mở PR từ `develop` vào `main` sau khi nghiệm thu xong mọi thứ, và do người phụ trách quyết định.
- Khi tạo PR bằng `gh pr create`, luôn đặt `--base develop`.
