"""Thông báo trong app, nhắc nợ, nhắc nhập hóa đơn điện lực.

Yêu cầu: FR-ROOM-08, FR-SUB-02. Phụ trách: Lợi.
"""

from fastapi import APIRouter

router = APIRouter(prefix="/notifications", tags=["notifications"])

# Router chỉ nhận/trả schema và gọi service; kiểm tra quyền bằng dependency trong app/api/deps.py.
