"""Ngày giờ theo múi giờ Việt Nam. Lưu UTC, nhưng 'hôm nay' của nghiệp vụ là ngày ở Việt Nam."""

from datetime import date, datetime
from zoneinfo import ZoneInfo

VN_TZ = ZoneInfo("Asia/Ho_Chi_Minh")


def today_vn() -> date:
    return datetime.now(VN_TZ).date()
