"""Tạo `app/data/dia_gioi_2025.json` (34 tỉnh, 3.321 phường/xã từ 1/7/2025).

Nguồn: gói npm `vietnam-address-database` (MIT, theo Nghị quyết 202/2025/QH15),
mã tỉnh và mã phường/xã theo danh mục của Tổng cục Thống kê.

Cách chạy (thư mục backend/):
    python -m scripts.tao_dia_gioi duong/dan/address.json
"""

import json
import sys
from pathlib import Path

from app.services.dia_gioi import DATA_FILE, fold


def build(source: list) -> dict:
    tables = {x["name"]: x["data"] for x in source if x.get("type") == "table"}
    wards_by_province: dict[str, list[dict]] = {}
    for w in tables["wards"]:
        wards_by_province.setdefault(w["province_code"], []).append({"code": w["ward_code"], "name": w["name"].strip()})
    provinces = []
    for p in tables["provinces"]:
        wards = sorted(wards_by_province.get(p["province_code"], []), key=lambda w: fold(w["name"]))
        provinces.append({"code": p["province_code"], "name": p["name"].strip(), "wards": wards})
    provinces.sort(key=lambda p: fold(p["name"].removeprefix("Thành phố ")))
    return {
        "nguon": "vietnam-address-database 1.1 (MIT), Nghị quyết 202/2025/QH15; mã theo danh mục Tổng cục Thống kê",
        "hieu_luc": "2025-07-01",
        "provinces": provinces,
    }


def main() -> None:
    source = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    data = build(source)
    n_wards = sum(len(p["wards"]) for p in data["provinces"])
    if len(data["provinces"]) != 34 or n_wards != 3321:
        sys.exit(f"Số liệu lạ: {len(data['provinces'])} tỉnh, {n_wards} phường/xã")
    DATA_FILE.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"Đã ghi {DATA_FILE}: {len(data['provinces'])} tỉnh, {n_wards} phường/xã")


if __name__ == "__main__":
    main()
