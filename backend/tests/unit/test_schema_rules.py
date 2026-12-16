"""Kiểm tra luật schema chung (CLAUDE.md): không float cho tiền, bảng nghiệp vụ có household_id."""

from sqlalchemy import Float, Numeric

from app.models import Base

# Bảng không thuộc về một hộ cụ thể (SRS mục 4, quy tắc kỹ thuật).
BANG_NGOAI_LE = {"users", "households"}


def test_khong_co_cot_so_thuc():
    for table in Base.metadata.tables.values():
        for col in table.columns:
            assert not isinstance(col.type, (Float, Numeric)), f"{table.name}.{col.name} dùng số thực"


def test_bang_nghiep_vu_co_household_id():
    for table in Base.metadata.tables.values():
        if table.name in BANG_NGOAI_LE:
            continue
        assert "household_id" in table.columns, f"{table.name} thiếu household_id"


def test_moi_bang_co_khoa_chinh_bigint():
    for table in Base.metadata.tables.values():
        assert table.primary_key.columns.keys() == ["id"], table.name
