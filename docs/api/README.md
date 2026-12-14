# Tài liệu API

FastAPI tự sinh tài liệu tại http://localhost:8000/docs. Ghi ở đây các quy ước chung:
- Tiền trả về dạng số nguyên đồng; giao diện tự định dạng.
- Lỗi quyền: 403 khi thiếu quyền sửa; 404 khi truy cập dữ liệu hộ/phòng khác.
