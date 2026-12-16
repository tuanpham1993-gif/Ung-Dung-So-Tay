"""Sổ chi tiêu hộ và sổ riêng người thuê.

Yêu cầu: FR-EXP-01..04, BR-10, BR-12. Phụ trách: Lợi.
"""

from fastapi import APIRouter

router = APIRouter(prefix="/expenses", tags=["expenses"])

# Router chỉ nhận/trả schema và gọi service; kiểm tra quyền bằng dependency trong app/api/deps.py.
