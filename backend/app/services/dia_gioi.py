"""Danh mục đơn vị hành chính hiện hành từ 1/7/2025: 34 tỉnh, thành và 3.321 phường, xã (hai cấp, không còn cấp huyện).

Dữ liệu là file tĩnh `app/data/dia_gioi_2025.json`, lấy từ danh mục và mã số của Nhà nước; danh mục đổi thì thay file.
Dạng: {"nguon": "...", "provinces": [{"code", "name", "wards": [{"code", "name"}]}]}, mã theo danh mục Nhà nước.
Địa chỉ đã lưu giữ cả mã lẫn tên lúc chọn, nên đổi danh mục sau này không làm sai địa chỉ cũ.
"""

import json
import re
import unicodedata
from functools import lru_cache
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "dia_gioi_2025.json"


@lru_cache(maxsize=1)
def _catalog() -> dict:
    data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    provinces = {p["code"]: p for p in data["provinces"]}
    wards = {p["code"]: {w["code"]: w["name"] for w in p["wards"]} for p in data["provinces"]}
    return {"provinces": provinces, "wards": wards}


def list_provinces() -> list[dict]:
    return [{"code": p["code"], "name": p["name"]} for p in _catalog()["provinces"].values()]


def list_wards(province_code: str) -> list[dict] | None:
    wards = _catalog()["wards"].get(province_code)
    if wards is None:
        return None
    return [{"code": code, "name": name} for code, name in wards.items()]


def lookup(province_code: str, ward_code: str) -> tuple[str, str] | None:
    """(tên tỉnh, tên phường/xã) nếu mã đúng và phường thuộc tỉnh đó, ngược lại None."""
    cat = _catalog()
    province = cat["provinces"].get(province_code)
    ward = cat["wards"].get(province_code, {}).get(ward_code)
    if province is None or ward is None:
        return None
    return province["name"], ward


def fold(text: str) -> str:
    """Bỏ dấu tiếng Việt, chữ thường: để so sánh và tìm kiếm không dấu."""
    text = text.replace("đ", "d").replace("Đ", "D")
    text = unicodedata.normalize("NFD", text)
    return "".join(c for c in text if unicodedata.category(c) != "Mn").lower()


_NOISE = re.compile(r"\b(so nha|so)\b")


def address_key(address_line: str, province_code: str, ward_code: str) -> str:
    """Khóa so trùng địa chỉ: "Số 12  Nguyễn Trãi." và "12 nguyen trai" ra cùng một khóa (cùng phường, cùng tỉnh)."""
    line = fold(address_line)
    line = re.sub(r"[^\w\s/]", " ", line)  # bỏ dấu câu, giữ "/" của số nhà như 12/3
    line = _NOISE.sub(" ", line)
    line = " ".join(line.split())
    return f"{province_code}|{ward_code}|{line}"
