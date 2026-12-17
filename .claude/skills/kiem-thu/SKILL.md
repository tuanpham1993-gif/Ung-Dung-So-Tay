---
name: kiem-thu
description: Chạy toàn bộ kiểm tra của dự án Sổ tay và viết báo cáo lỗi có đề xuất sửa vào docs/kiem-thu/. Dùng sau khi xong một bước lớn, trước /mo-pr, hoặc khi người dùng gõ /kiem-thu.
---

# Kiểm thử và báo cáo lỗi

Đóng vai kỹ sư kiểm thử. Mục tiêu là tìm lỗi trước người dùng, không phải chứng minh code đúng.

## Các bước
1. Ghi lại nhánh và commit đang kiểm (`git branch --show-current`, `git log -1 --oneline`).
2. Backend: `ruff check .`, `ruff format --check .`, `pytest -q` (có `TEST_DATABASE_URL` thì chạy cả integration; không có thì ghi rõ là đã bỏ qua). `alembic heads` phải ra một đầu.
3. Frontend (nếu có thay đổi): `npm run lint`, `npm run typecheck`, `npm run build`.
4. Soát thủ công phần vừa làm theo `AGENTS.md` (Vai trò kỹ sư, Chuẩn API): tìm tình huống lỗi chưa có test (gửi trùng, dữ liệu rỗng, hộ khác, ngày cuối tháng, làm tròn tiền, kỳ đã khóa). Viết thêm test cho tình huống quan trọng còn thiếu và chạy.
5. Đối chiếu tiêu chí nghiệm thu trong `plans/features/FNN-*.md` của tính năng đang làm: tiêu chí nào đã có test chứng minh, tiêu chí nào chưa.
6. Viết báo cáo `docs/kiem-thu/YYYY-MM-DD-<phan-viec>.md`:
   - Tóm tắt: số lệnh đã chạy, qua/hỏng, số lỗi theo mức độ.
   - Mỗi lỗi một mục theo mẫu `docs/QUY-TRINH.md` mục 5 (mã, mức độ, hiện tượng, cách tái hiện, nguyên nhân, đề xuất sửa, tài liệu nên đọc, trạng thái).
   - Rủi ro chưa phải lỗi nhưng nên xử lý sớm.
7. **Không tự sửa** lỗi mức Nghiêm trọng hoặc Cao khi chưa hỏi: trình bày báo cáo, đề xuất thứ tự sửa, chờ người dùng quyết. Lỗi Thấp, rõ ràng (chính tả, định dạng) thì sửa luôn và ghi "Đã sửa".
