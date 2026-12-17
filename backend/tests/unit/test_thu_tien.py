"""Quy tắc thu tiền và trạng thái thu của kỳ (F08 FR-ROOM-06, F07 FR-ROOM-01)."""

from datetime import date

from app.services.collection import InvoiceFigures, check_amount, paid_state, tenancy_figures

TODAY = date(2026, 12, 12)


def test_trang_thai_theo_so_da_tra():
    assert paid_state(3_692_000, 0) == "sent"
    assert paid_state(3_692_000, 1_000_000) == "partially_paid"
    assert paid_state(3_692_000, 3_692_000) == "paid"
    assert paid_state(0, 0) == "paid"
    assert paid_state(-200_000, -100_000) == "partially_paid"  # đã trả lại một nửa
    assert paid_state(-200_000, -200_000) == "paid"


def test_chan_thu_qua_va_sai_dau():
    assert check_amount(3_692_000, 0, 3_692_000) is None
    assert check_amount(3_692_000, 3_000_000, 692_000) is None
    assert check_amount(3_692_000, 3_000_000, 700_000) == "Số tiền lớn hơn số còn lại 692.000đ"
    assert check_amount(3_692_000, 3_692_000, 1) == "Hóa đơn này đã thu đủ"
    assert check_amount(3_692_000, 0, -1) == "Số tiền phải lớn hơn 0"
    assert check_amount(-200_000, 0, 200_000) == "Hóa đơn này là tiền trả lại cho người thuê"
    assert check_amount(-200_000, 0, -200_000) is None


def inv(status="sent", total=3_000_000, paid=0, due=date(2026, 12, 10)):
    return InvoiceFigures(status, total, paid, due)


def test_trang_thai_nguoi_thue_trong_ky():
    assert tenancy_figures([], TODAY).status == "no_invoice"
    assert tenancy_figures([inv("draft")], TODAY).status == "draft"
    assert tenancy_figures([inv(due=date(2026, 12, 20))], TODAY).status == "waiting"
    assert tenancy_figures([inv("partially_paid", paid=1_000_000, due=date(2026, 12, 20))], TODAY).status == "partial"
    assert tenancy_figures([inv()], TODAY).status == "overdue"  # quá hạn 10/12
    assert tenancy_figures([inv("paid", paid=3_000_000)], TODAY).status == "paid"


def test_dieu_chinh_giam_sau_khi_da_thu_du_thi_con_phai_tra_lai():
    figs = tenancy_figures([inv("paid", paid=3_000_000), inv(total=-50_000, due=None)], TODAY)
    assert (figs.status, figs.billed, figs.paid, figs.owed) == ("refund", 2_950_000, 3_000_000, -50_000)


def test_ban_nhap_khong_tinh_vao_phai_thu():
    figs = tenancy_figures([inv("paid", paid=3_000_000), inv("draft", total=100_000)], TODAY)
    assert (figs.billed, figs.owed, figs.status) == (3_000_000, 0, "draft")
