"""Đăng ký, đăng nhập, cấp và khóa tài khoản.

Yêu cầu: FR-AUTH-01..05. Phụ trách: Tuấn.
"""
from fastapi import APIRouter

router = APIRouter(prefix="/auth", tags=["auth"])

# Router chỉ nhận/trả schema và gọi service; kiểm tra quyền bằng dependency trong app/api/deps.py.
