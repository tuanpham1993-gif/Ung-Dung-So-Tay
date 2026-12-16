"""VietQR, nút Đã thu, webhook tự khớp chuyển khoản.

Yêu cầu: FR-ROOM-05..07, BR-05. Phụ trách: Lợi.
"""

from fastapi import APIRouter

router = APIRouter(prefix="/payments", tags=["payments"])

# Router chỉ nhận/trả schema và gọi service; kiểm tra quyền bằng dependency trong app/api/deps.py.
