"""Xuất Excel, báo cáo năm.

Yêu cầu: FR-REP-01..02. Phụ trách: Lợi.
"""

from fastapi import APIRouter

router = APIRouter(prefix="/reports", tags=["reports"])

# Router chỉ nhận/trả schema và gọi service; kiểm tra quyền bằng dependency trong app/api/deps.py.
