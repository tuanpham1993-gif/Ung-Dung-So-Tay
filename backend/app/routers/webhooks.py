"""Nhận webhook từ cổng đối soát (SePay/Casso). Yêu cầu: FR-ROOM-07, FR-SUB-03, BR-05. Phụ trách: Lợi.

Bắt buộc: xác thực chữ ký, lưu bank_transactions trước, chống trùng theo mã giao dịch.
"""

from fastapi import APIRouter

router = APIRouter(prefix="/webhooks", tags=["webhooks"])
