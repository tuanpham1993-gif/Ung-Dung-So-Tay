"""Kỳ, chỉ số, hóa đơn điện lực, tạo và gửi hóa đơn.

Yêu cầu: FR-ROOM-01, 03, 04, 11, BR-01, BR-03, BR-04, BR-08, BR-14, BR-15, BR-21. Phụ trách: Tuấn.
"""

from fastapi import APIRouter

router = APIRouter(prefix="/billing", tags=["billing"])

# Router chỉ nhận/trả schema và gọi service; kiểm tra quyền bằng dependency trong app/api/deps.py.
