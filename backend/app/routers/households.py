"""Thiết lập nhà: dãy, lầu, phòng, bảng phí, đồng hồ, loại xe, chu kỳ.

Yêu cầu: FR-SET-01..09, BR-02, BR-13, BR-16, BR-17, BR-19. Phụ trách: Tuấn.
"""
from fastapi import APIRouter

router = APIRouter(prefix="/households", tags=["households"])

# Router chỉ nhận/trả schema và gọi service; kiểm tra quyền bằng dependency trong app/api/deps.py.
