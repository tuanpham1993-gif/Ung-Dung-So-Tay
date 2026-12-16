# Quy trình làm việc – Sổ tay tài chính gia đình

Một người làm (Tuấn) cùng Claude Code. Claude viết code và tự kiểm tra; Tuấn duyệt kế hoạch, duyệt kết quả, thử bằng tay và quyết định gộp.

## 1. Giờ làm việc hằng ngày

| Ca | Giờ | Nên làm gì | Vì sao |
|---|---|---|---|
| Sáng | 07:00 – 12:00 | Việc khó nhất: thiết kế API, bảng dữ liệu, công thức tiền, sửa lỗi khó | Đầu óc tỉnh nhất, ít sai ở phần rủi ro cao |
| Nghỉ trưa | 12:00 – 13:30 | Nghỉ hẳn, không nhìn code | |
| Chiều | 13:30 – 17:00 | Giao diện, màn hình, thử bằng tay trên điện thoại, đọc báo cáo kiểm thử và sửa lỗi | Việc nhìn và bấm, cần ít tập trung sâu hơn |
| Nghỉ tối | 17:00 – 18:00 | Ăn tối, vận động | |
| Tối 1 | 18:00 – 21:30 | Làm nốt bước đang dở, `/mo-pr`, gộp PR khi CI xanh | Đóng gói việc trong ngày |
| Tối 2 | 21:30 – 00:00 | Việc nhẹ: đọc tài liệu, đọc diff, viết kế hoạch ngày mai, `/ket-thuc-ngay` | Không mở việc mới sau 22:00 để tránh lỗi do mệt |

Mốc cố định:
- **07:00** `/bat-dau-ngay`: đọc tiến độ, việc dở, lỗi đang mở, chốt 1–3 việc của ngày.
- **12:00, 17:00** commit phần đang làm (kể cả chưa xong) trên nhánh tính năng.
- **23:30** `/ket-thuc-ngay`: cập nhật `plans/plan.md`, ghi nhật ký, ghi việc của ngày mai.
- **Chủ nhật tối**: xem lại tuần (mục 4).

## 2. Nhánh git: mỗi tính năng một nhánh

Cách làm chuyên nghiệp là **một repo, mỗi tính năng một nhánh** (Git Flow), không phải mỗi tính năng một repo: các tính năng dùng chung bảng dữ liệu, migration và phân quyền, tách repo sẽ không chạy được cùng nhau.

```
feature/f07-hoa-don-thang ─┐
feature/f08-thanh-toan ────┼──> develop (gộp, kiểm thử tích hợp) ──> main (nghiệm thu, dùng thật)
fix/sua-loi-lam-tron ──────┘
```

- `feature/fNN-ten`: một phần việc của tính năng FNN, tách từ `develop`, sống 1–3 ngày.
- `develop`: nơi gom code để kiểm thử cả hệ thống. CI phải xanh trước mỗi lần gộp.
- `main`: chỉ nhận từ `develop` khi chạy đủ tiêu chí nghiệm thu SRS mục 7. Mỗi lần lên `main` gắn tag phiên bản (`v0.1.0`, `v0.2.0`…).
- Sửa lỗi gấp trên bản đang dùng thật: `hotfix/ten` tách từ `main`, gộp vào cả `main` và `develop`.

## 3. Vòng một tính năng

1. `/lap-plan FNN`: Claude đọc SRS/BA/code, viết "Cách làm" và **các tình huống lỗi lường trước**, rồi dừng.
2. Tuấn duyệt kế hoạch (sửa chỗ sai, chốt câu hỏi mở).
3. Test trước với công thức tiền: Claude viết test từ con số trong SRS mục 7, Tuấn duyệt con số, rồi mới code.
4. Làm từng bước nhỏ; mỗi bước có test chạy qua.
5. `/kiem-thu`: chạy toàn bộ kiểm tra và ghi báo cáo lỗi vào `docs/kiem-thu/`.
6. Tuấn đọc báo cáo, thử bằng tay trên điện thoại, quyết định sửa gì.
7. `/mo-pr`: soát luật, cập nhật `plans/`, tạo PR vào `develop`. CI xanh thì gộp.

## 4. Mỗi tuần (Chủ nhật tối, 30 phút)

- So tiến độ trong `plans/plan.md` với đợt trong `docs/PHAN-CONG.md`; chốt việc tuần sau.
- `docker compose up`, đăng nhập nhà mẫu, đi một vòng các màn đã xong.
- Xem các báo cáo trong `docs/kiem-thu/` còn lỗi mở nào.
- Rà `AGENTS.md`: Claude sai lặp lại điều gì thì thêm luật.

## 5. Báo cáo lỗi sau mỗi lần kiểm thử

Mỗi lần `/kiem-thu` tạo `docs/kiem-thu/YYYY-MM-DD-<phan-viec>.md`. Mỗi lỗi một mục:

| Trường | Nội dung |
|---|---|
| Mã | `L-YYYYMMDD-NN` |
| Mức độ | **Nghiêm trọng** (sai tiền, lộ dữ liệu hộ khác, mất dữ liệu) · **Cao** (chức năng chính hỏng) · **Trung bình** (có cách né) · **Thấp** (hiển thị, chữ) |
| Hiện tượng | Thấy gì, ở màn hình hoặc API nào |
| Cách tái hiện | Các bước, dữ liệu dùng |
| Nguyên nhân | Đã xác định hay còn là giả thuyết, file:dòng |
| Đề xuất sửa | Cách sửa, ảnh hưởng đến phần khác, test cần thêm |
| Tài liệu nên đọc | Mục SRS/BA, tài liệu thư viện liên quan, để Tuấn tự nghiên cứu |
| Trạng thái | Mở · Đang sửa · Đã sửa (commit) · Không sửa (lý do) |

Lỗi mức Nghiêm trọng hoặc Cao: không gộp vào `develop` cho đến khi sửa xong.
