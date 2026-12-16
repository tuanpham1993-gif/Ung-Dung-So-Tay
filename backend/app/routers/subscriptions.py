"""Dùng thử, gói, gia hạn, hết hạn, quản trị gói.

Yêu cầu: FR-SUB-01..05. Phụ trách: Lợi.
"""

from fastapi import APIRouter

router = APIRouter(prefix="/subscriptions", tags=["subscriptions"])

# Router chỉ nhận/trả schema và gọi service; kiểm tra quyền bằng dependency trong app/api/deps.py.
