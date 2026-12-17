---
name: mo-pr
description: Kiểm tra toàn bộ, soát luật, cập nhật tiến độ rồi tạo pull request vào develop cho dự án Sổ tay. Dùng khi xong một phần việc hoặc khi người dùng gõ /mo-pr.
---

# Kiểm tra và mở pull request

## Các bước
1. `git status` và `git branch --show-current`. Nếu đang ở `main` hoặc `develop`: dừng, đề nghị tạo nhánh đúng tên theo `AGENTS.md`.
2. Backend (nếu có thay đổi trong `backend/`): `ruff check .`, `ruff format --check .`, `pytest`. Nếu có migration mới: `alembic heads` phải ra đúng một đầu.
3. Frontend (nếu có thay đổi trong `frontend/`): `npm run lint`, `npm run typecheck`, `npm run build`.
4. Bước nào hỏng thì sửa rồi chạy lại. Không bỏ qua, không tắt test.
5. Gọi subagent `reviewer` với diff so với `origin/develop`. Sửa mọi vi phạm mức "Phải sửa"; mức "Nên sửa" thì báo người dùng.
6. Cập nhật tiến độ: tick `[x]` các việc đã xong trong `plans/features/FNN-*.md`, cập nhật "Trạng thái" (thường là "Chờ review") và "Việc xong" trong `plans/plan.md`. Đổi bảng thì cập nhật `docs/database/ERD.md`.
7. Commit theo `AGENTS.md` (ví dụ `feat(F07, FR-ROOM-04): tạo hóa đơn tháng`).
8. Cho người dùng xem tóm tắt thay đổi và nội dung PR, **hỏi trước khi push**. Được đồng ý thì `git push -u origin <nhánh>` và `gh pr create --base develop`, điền mẫu `.github/pull_request_template.md` (mã FR/BR, các ô kiểm tra đã làm).
9. Trả về đường dẫn PR. Khi CI xanh, người dùng tự gộp PR vào `develop`.
