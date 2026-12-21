"""VietQR (F08, FR-ROOM-05, BR-05): dựng chuỗi mã chuyển khoản nhanh NAPAS 247 và mã chuyển khoản của hóa đơn.

Hàm THUẦN, không truy cập DB, không gọi mạng. Chuỗi theo chuẩn EMVCo QR (mã QR động có số tiền):
tag 00 phiên bản, 01 kiểu động, 38 tài khoản nhận (GUI A000000727, BIN + số tài khoản, dịch vụ QRIBFTTA),
53 tiền tệ 704, 54 số tiền, 58 quốc gia, 62/08 nội dung, 63 CRC16-CCITT (đa thức 0x1021, khởi tạo 0xFFFF).
"""

import re
import secrets

import segno

# Bỏ ký tự dễ nhầm (0/O, 1/I) để người thuê gõ tay không sai.
_CODE_CHARS = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
MAX_CONTENT = 23  # nội dung chuyển khoản ngắn để mọi ngân hàng nhận đủ
_ACCOUNT = re.compile(r"[0-9A-Za-z]{4,19}")


def _field(tag: str, value: str) -> str:
    if len(value) > 99:
        raise ValueError("Trường QR dài quá 99 ký tự")
    return f"{tag}{len(value):02d}{value}"


def crc16_ccitt(data: str) -> str:
    """CRC16-CCITT (false), 4 ký tự hex in hoa."""
    crc = 0xFFFF
    for byte in data.encode("ascii"):
        crc ^= byte << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) & 0xFFFF if crc & 0x8000 else (crc << 1) & 0xFFFF
    return f"{crc:04X}"


def build_payload(bank_bin: str, account_no: str, amount: int, content: str) -> str:
    """Chuỗi VietQR cho số tiền `amount` (đồng, > 0) và nội dung `content` (chữ in hoa và số)."""
    if not re.fullmatch(r"\d{6}", bank_bin):
        raise ValueError("Mã số ngân hàng phải gồm 6 chữ số")
    if not _ACCOUNT.fullmatch(account_no):
        raise ValueError("Số tài khoản chỉ gồm chữ và số, 4 đến 19 ký tự")
    if amount <= 0:
        raise ValueError("Số tiền phải lớn hơn 0")
    if not re.fullmatch(rf"[A-Z0-9]{{1,{MAX_CONTENT}}}", content):
        raise ValueError("Nội dung chuyển khoản chỉ gồm chữ in hoa và số, tối đa 23 ký tự")
    beneficiary = _field("00", bank_bin) + _field("01", account_no)
    merchant = _field("00", "A000000727") + _field("01", beneficiary) + _field("02", "QRIBFTTA")
    body = (
        _field("00", "01")
        + _field("01", "12")
        + _field("38", merchant)
        + _field("53", "704")
        + _field("54", str(amount))
        + _field("58", "VN")
        + _field("62", _field("08", content))
        + "6304"
    )
    return body + crc16_ccitt(body)


def qr_svg(payload: str) -> str:
    """Ảnh QR dạng SVG (chuỗi), nền trắng viền 2 ô, chèn thẳng vào trang."""
    qr = segno.make(payload, error="m")
    return qr.svg_inline(scale=4, border=2, dark="#000000", light="#ffffff", omitsize=False)


def make_transfer_code(room_code: str, year: int, month: int, rng=secrets.choice) -> str:
    """Mã chuyển khoản (BR-05), ví dụ P3T1126K7Q2: mã phòng (chữ, số) + T + tháng + năm 2 số + 4 ký tự ngẫu nhiên."""
    room = re.sub(r"[^A-Z0-9]", "", room_code.upper())[:6] or "P"
    suffix = "".join(rng(_CODE_CHARS) for _ in range(4))
    return f"{room}T{month:02d}{year % 100:02d}{suffix}"
