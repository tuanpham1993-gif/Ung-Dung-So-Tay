---
name: bat-dau-ngay
description: Mở đầu ngày làm việc của dự án Sổ tay lúc 7 giờ sáng: tóm tắt tiến độ, việc dở, lỗi đang mở và chốt việc trong ngày. Dùng khi người dùng gõ /bat-dau-ngay.
---

# Bắt đầu ngày

1. `git status`, `git branch --show-current`, `git log --oneline -5`; `git fetch` rồi so nhánh hiện tại với `origin/develop`.
2. Đọc `plans/plan.md` (Đang làm, Vấn đề còn mở, Nhật ký gần nhất) và file tính năng đang làm.
3. Đọc báo cáo mới nhất trong `docs/kiem-thu/`: liệt kê lỗi còn Mở theo mức độ.
4. Trả lời ngắn, theo ca làm việc trong `docs/QUY-TRINH.md`:
   - Hôm qua đã xong gì, đang dở gì (nhánh nào, bước nào).
   - Lỗi Nghiêm trọng/Cao còn mở (nếu có): làm trước.
   - Đề xuất 1–3 việc cho hôm nay: việc khó cho ca sáng, giao diện và thử bằng tay cho ca chiều, đóng gói và PR cho ca tối.
   - Rủi ro hoặc câu hỏi cần chủ dự án quyết.
5. Không sửa file nào trong bước này. Chờ người dùng chốt việc.
