"""Người thuê, lượt thuê, xe, trả phòng, hoàn cọc.

Yêu cầu: FR-ROOM-02, FR-ROOM-09, BR-06, BR-20, BR-22. Phụ trách: Tuấn.
"""
from fastapi import APIRouter

router = APIRouter(prefix="/tenancies", tags=["tenancies"])

# Router chỉ nhận/trả schema và gọi service; kiểm tra quyền bằng dependency trong app/api/deps.py.
