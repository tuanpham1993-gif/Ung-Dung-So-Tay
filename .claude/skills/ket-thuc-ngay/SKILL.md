---
name: ket-thuc-ngay
description: Đóng ngày làm việc của dự án Sổ tay: commit phần dở, cập nhật plans/plan.md, ghi nhật ký và việc ngày mai. Dùng khi người dùng gõ /ket-thuc-ngay.
---

# Kết thúc ngày

1. `git status`. Có thay đổi chưa commit: chạy test nhanh, rồi commit trên nhánh tính năng (`wip(FNN): ...` nếu chưa xong). Không commit lên `develop` hay `main`.
2. Cập nhật `plans/plan.md`:
   - "Đang làm": nhánh, bước đang dở, bước tiếp theo cụ thể.
   - "Vấn đề còn mở": thêm câu hỏi hoặc rủi ro mới phát sinh hôm nay; bỏ những việc đã giải quyết.
   - "Nhật ký": một dòng `YYYY-MM-DD: <đã làm gì, kết quả test>`.
   - Tick việc đã xong trong file tính năng (chỉ khi có test).
3. Commit thay đổi của `plans/` (`docs(plans): cập nhật cuối ngày YYYY-MM-DD`).
4. Trả lời ngắn: hôm nay xong gì, mai bắt đầu từ đâu, việc gì cần chủ dự án nghĩ trước.
