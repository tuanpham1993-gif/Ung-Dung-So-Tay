"""Trang người thuê: phòng của mình, hóa đơn, quét QR.

Yêu cầu: FR-TEN-01..04. Phụ trách: Lợi.
"""

from fastapi import APIRouter

router = APIRouter(prefix="/tenant-portal", tags=["tenant_portal"])

# Router chỉ nhận/trả schema và gọi service; kiểm tra quyền bằng dependency trong app/api/deps.py.
