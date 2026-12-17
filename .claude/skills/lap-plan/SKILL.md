---
name: lap-plan
description: Lập kế hoạch cho một tính năng FNN hoặc một việc của dự án Sổ tay trước khi code. Dùng khi bắt đầu tính năng mới, việc lớn, hoặc khi người dùng gõ /lap-plan FNN.
---

# Lập kế hoạch tính năng

Đầu vào: mã tính năng (ví dụ `F07`) và, nếu có, việc cụ thể trong tính năng đó.

## Các bước
1. Đọc `plans/plan.md` (trạng thái, người làm, phụ thuộc) và `plans/features/FNN-*.md`.
2. Đọc các FR-xx trong `docs/SRS.md` và BR-xx trong `docs/BA.md` mà file tính năng liệt kê. Chép đúng con số trong tiêu chí nghiệm thu, không tự đặt số.
3. Kiểm tra phụ thuộc: tính năng cần trước (mục "Phụ thuộc chính" trong `plans/plan.md`) đã có trong `develop` chưa. Chưa có thì nói rõ và đề xuất dùng hàm giả theo `docs/PHAN-CONG.md` mục 2.
4. Đọc code liên quan hiện có (models, repositories, services, routers, tests, màn hình) để không làm lại việc đã có.
5. Viết mục `## Cách làm` vào cuối `plans/features/FNN-*.md` (thay mục cũ nếu đã có):
   - Nhánh: `feature/fNN-ten-ngan` tách từ `develop`
   - Bảng/migration mới hoặc đổi (nếu có), `down_revision` dự kiến
   - Danh sách file sẽ tạo/sửa, theo lớp Router → Service → Repository → Model, và màn hình
   - Test sẽ viết, gắn với từng tiêu chí nghiệm thu
   - Rủi ro, câu hỏi còn mở (cũng ghi vào "Vấn đề còn mở" trong `plans/plan.md`)
   - Các bước nhỏ theo thứ tự, mỗi bước kết thúc bằng test chạy được
6. **Dừng lại**, tóm tắt kế hoạch cho người dùng và chờ duyệt. Không tạo nhánh, không viết code trước khi được duyệt.
7. Nếu kế hoạch phải đổi hàm điểm nối (`docs/PHAN-CONG.md` mục 2) hoặc bảng của tính năng khác, nêu rõ trong kế hoạch.
