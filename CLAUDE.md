@AGENTS.md

# Phần riêng cho Claude Code

## Quy trình mỗi phiên
1. Đầu phiên: đọc `plans/plan.md` để biết tính năng nào đang làm, của ai.
2. Tính năng hoặc việc mới: dùng skill `/lap-plan FNN`, chờ người dùng duyệt kế hoạch rồi mới code.
3. Code xong một bước: chạy test, tick việc trong `plans/features/`.
4. Xong cả phần việc: dùng skill `/mo-pr` (kiểm tra, gọi subagent `reviewer`, tạo PR vào `develop`).
5. Chưa rõ yêu cầu thì hỏi người dùng; không đoán công thức tiền.

## Skill theo phần việc (trong `.claude/skills/`)
- Bảng, model, migration → `sotay-database-schema`
- Đăng nhập, tài khoản, phân quyền → `sotay-auth-permission`
- Thiết lập nhà, hóa đơn, thanh toán, trả phòng, hoàn cọc → `sotay-room-billing`
- Lập kế hoạch tính năng → `lap-plan`; kiểm tra và mở PR → `mo-pr`

## Tự động (`.claude/settings.json`)
- Sau mỗi lần sửa file Python trong `backend/`: tự chạy `ruff format` và `ruff check --fix`.
- Trước khi kết thúc lượt: tự chạy `pytest tests/unit tests/api -q`; test hỏng thì phải sửa tiếp.
