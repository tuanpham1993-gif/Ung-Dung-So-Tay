"""Danh sách ngân hàng cho VietQR (F08, FR-ROOM-05): mã ngắn, tên, mã số ngân hàng (BIN) do NAPAS cấp.

Nguồn: danh sách công khai của VietQR (api.vietqr.io/v2/banks, đọc 21/12/2026). Đã đối chiếu với danh sách BIN của
Ngân hàng Nhà nước (sbv.gov.vn, tính đến 31/12/2023) cho Vietcombank 970436 và Techcombank 970407. Muốn thêm ngân hàng:
thêm một dòng ở đây, kèm nguồn đối chiếu. Đây là dữ liệu tra cứu chung, không phải cài đặt của một nhà.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Bank:
    code: str  # mã ngắn lưu ở households.bank_code
    name: str
    bin: str


BANKS: tuple[Bank, ...] = (
    Bank("VCB", "Vietcombank", "970436"),
    Bank("TCB", "Techcombank", "970407"),
    Bank("MB", "MB Bank", "970422"),
    Bank("ACB", "ACB", "970416"),
    Bank("BIDV", "BIDV", "970418"),
    Bank("ICB", "VietinBank", "970415"),
    Bank("VBA", "Agribank", "970405"),
    Bank("TPB", "TPBank", "970423"),
    Bank("VPB", "VPBank", "970432"),
    Bank("STB", "Sacombank", "970403"),
    Bank("SHB", "SHB", "970443"),
    Bank("HDB", "HDBank", "970437"),
    Bank("VIB", "VIB", "970441"),
    Bank("OCB", "OCB", "970448"),
    Bank("MSB", "MSB", "970426"),
    Bank("SEAB", "SeABank", "970440"),
    Bank("LPB", "LPBank", "970449"),
    Bank("EIB", "Eximbank", "970431"),
    Bank("SCB", "SCB", "970429"),
    Bank("NAB", "Nam A Bank", "970428"),
    Bank("BAB", "Bac A Bank", "970409"),
    Bank("VIETBANK", "VietBank", "970433"),
    Bank("PVCB", "PVcomBank", "970412"),
    Bank("ABB", "ABBANK", "970425"),
    Bank("BVB", "BaoViet Bank", "970438"),
    Bank("KLB", "Kienlongbank", "970452"),
    Bank("NCB", "NCB", "970419"),
    Bank("VCCB", "Viet Capital Bank", "970454"),
)

_BY_CODE = {b.code: b for b in BANKS}


def find_bank(code: str | None) -> Bank | None:
    """Tìm theo mã ngắn; giá trị cũ gõ tự do không có trong danh sách thì trả None (không đoán)."""
    return _BY_CODE.get((code or "").strip().upper())
