"""VietQR thuần (F08, FR-ROOM-05, BR-05): CRC, chuỗi mã, mã chuyển khoản, danh sách ngân hàng."""

import re

import pytest

from app.services import bank_catalog, vietqr


def test_crc16_ccitt_vecto_chuan():
    assert vietqr.crc16_ccitt("123456789") == "29B1"  # vectơ chuẩn của CRC-16/CCITT-FALSE
    assert vietqr.crc16_ccitt("") == "FFFF"


def test_chuoi_vietqr_dung_tung_tag():
    payload = vietqr.build_payload("970436", "0123456789", 3_692_000, "P3T1126K7Q2")
    assert payload.startswith("000201010212")
    # tag 38: GUI + (BIN + số tài khoản) + dịch vụ
    assert "0010A000000727" in payload
    assert "0006970436" in payload and "01100123456789" in payload
    assert "0208QRIBFTTA" in payload
    assert "5303704" in payload and "54073692000" in payload and "5802VN" in payload
    assert "62150811P3T1126K7Q2" in payload  # tag 62 dài 15 = 08 + 11 + 11 ký tự nội dung
    assert payload[-8:-4] == "6304"
    assert payload[-4:] == vietqr.crc16_ccitt(payload[:-4])


def test_do_dai_cac_truong_khop_noi_dung():
    payload = vietqr.build_payload("970407", "19031234567890", 250_000, "R1T0126AAAA")
    i = 0
    seen = {}
    while i < len(payload):  # đọc lần lượt từng trường cấp 1: tag(2) + độ dài(2) + giá trị
        tag, length = payload[i : i + 2], int(payload[i + 2 : i + 4])
        seen[tag] = payload[i + 4 : i + 4 + length]
        assert len(seen[tag]) == length
        i += 4 + length
    assert i == len(payload)
    assert list(seen) == ["00", "01", "38", "53", "54", "58", "62", "63"]


@pytest.mark.parametrize(
    "args",
    [
        ("97043", "0123456789", 1000, "ABC"),  # BIN thiếu số
        ("970436", "12", 1000, "ABC"),  # số tài khoản quá ngắn
        ("970436", "0123 456", 1000, "ABC"),  # có khoảng trắng
        ("970436", "0123456789", 0, "ABC"),  # không có số tiền
        ("970436", "0123456789", -5, "ABC"),  # số tiền âm
        ("970436", "0123456789", 1000, "p3 thanh toán"),  # có dấu và chữ thường
        ("970436", "0123456789", 1000, "A" * 24),  # quá dài
    ],
)
def test_du_lieu_sai_bi_tu_choi(args):
    with pytest.raises(ValueError):
        vietqr.build_payload(*args)


def test_anh_qr_la_svg():
    svg = vietqr.qr_svg(vietqr.build_payload("970436", "0123456789", 1000, "P1T1226ABCD"))
    assert svg.startswith("<svg") and svg.rstrip().endswith("</svg>")


def test_ma_chuyen_khoan_dang_va_khong_dau():
    code = vietqr.make_transfer_code("P3", 2026, 11, rng=lambda chars: chars[0])
    assert code == "P3T1126AAAA"
    random_code = vietqr.make_transfer_code("Phòng 3-A", 2027, 1)
    assert re.fullmatch(r"[A-Z0-9]{1,6}T0127[A-HJ-NP-Z2-9]{4}", random_code)
    assert len(random_code) <= vietqr.MAX_CONTENT
    # mã phòng toàn ký tự lạ vẫn ra mã hợp lệ
    assert vietqr.make_transfer_code("---", 2026, 12).startswith("PT1226")


def test_ma_chuyen_khoan_ngau_nhien_it_trung():
    codes = {vietqr.make_transfer_code("P1", 2026, 11) for _ in range(300)}
    assert len(codes) > 250  # 32^4 khả năng, 300 lần hầu như không trùng


def test_danh_sach_ngan_hang():
    assert bank_catalog.find_bank("vcb").bin == "970436"
    assert bank_catalog.find_bank("TCB").bin == "970407"
    assert bank_catalog.find_bank("Vietcombank") is None  # giá trị gõ tự do cũ: không đoán
    assert bank_catalog.find_bank(None) is None
    codes = [b.code for b in bank_catalog.BANKS]
    bins = [b.bin for b in bank_catalog.BANKS]
    assert len(set(codes)) == len(codes) and len(set(bins)) == len(bins)
    assert all(re.fullmatch(r"970\d{3}", b) for b in bins)
