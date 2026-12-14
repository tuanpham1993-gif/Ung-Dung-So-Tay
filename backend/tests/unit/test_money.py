from app.core.money import format_vnd, round_half_up_div, round_to_thousand


def test_round_half_up_div():
    assert round_half_up_div(2_000_000 * 16, 31) == 1_032_258
    assert round_half_up_div(5, 2) == 3


def test_round_to_thousand():
    assert round_to_thousand(1_032_258) == 1_032_000
    assert round_to_thousand(1_032_500) == 1_033_000


def test_format_vnd():
    assert format_vnd(3_692_000) == "3.692.000đ"
