"""Giới hạn số lần gọi theo địa chỉ IP, cho đường công khai không cần đăng nhập (đoán đường dẫn hóa đơn).

Bộ nhớ trong một tiến trình: đủ để chặn dò đường dẫn từ một máy; khi chạy nhiều tiến trình thì mỗi tiến trình đếm riêng
(giới hạn thực tế gấp số tiến trình lần). Muốn chặt hơn thì chuyển sang Redis hoặc chặn ở máy chủ web phía trước.
"""

import time
from collections import defaultdict, deque

from fastapi import Request

from app.core.errors import AppError


class RateLimiter:
    def __init__(self, limit: int, window_seconds: int):
        self.limit = limit
        self.window = window_seconds
        self._hits: dict[str, deque[float]] = defaultdict(deque)

    def check(self, key: str, now: float | None = None) -> None:
        now = time.monotonic() if now is None else now
        hits = self._hits[key]
        while hits and now - hits[0] > self.window:
            hits.popleft()
        if len(hits) >= self.limit:
            raise AppError(429, "Bạn thao tác quá nhanh, vui lòng thử lại sau ít phút")
        hits.append(now)
        if len(self._hits) > 10_000:  # không để bộ nhớ phình khi bị dò từ nhiều IP
            for k in [k for k, v in self._hits.items() if not v or now - v[-1] > self.window]:
                del self._hits[k]


public_limiter = RateLimiter(limit=60, window_seconds=60)


def limit_public(request: Request) -> None:
    public_limiter.check(request.client.host if request.client else "unknown")
