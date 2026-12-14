# Trang quản trị – bản demo (Lợi)

Yêu cầu: SRS mục 3.8 (FR-ADM-01..10), BA mục 6.5, BR-23.

| Trang | Đường dẫn | Yêu cầu |
|---|---|---|
| Tổng quan | `/quan-tri` | FR-ADM-02 |
| Danh sách hộ, chi tiết hộ | `/quan-tri/ho`, `/quan-tri/ho/[id]` | FR-ADM-03, 04, 07 |
| Đối soát tiền gói | `/quan-tri/thanh-toan` | FR-ADM-05 |
| Doanh thu | `/quan-tri/doanh-thu` | FR-ADM-09 |
| Bảng giá gói | `/quan-tri/bang-gia` | FR-ADM-08 |
| Nhật ký | `/quan-tri/nhat-ky` | FR-ADM-06 |

## Hiện trạng
- Dữ liệu lấy từ `mock-data.ts`; thao tác lưu trong `store.tsx` (bộ nhớ trình duyệt, tải lại là mất).
- Chưa kiểm tra quyền: bản thật phải chặn ở máy chủ bằng `require_system_admin` (FR-ADM-01).

## Chuyển sang API thật
1. Backend: thêm router `admin` với các endpoint tương ứng, mọi endpoint dùng `require_system_admin`, mọi thao tác ghi `audit_logs` kèm lý do.
2. Frontend: trong `store.tsx`, thay từng hàm (`activatePlan`, `matchTransaction`, …) bằng lời gọi `api()` từ `src/lib/api.ts`; giữ nguyên chữ ký hàm để các trang không phải sửa.
3. Bỏ `DEMO_TODAY` trong `labels.ts`, dùng ngày thật.
4. Xóa `mock-data.ts` và phần `generateStaticParams` trong `src/app/quan-tri/ho/[id]/page.tsx`.
