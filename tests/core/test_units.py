import math

import pytest

from drawingscale.core import units as u

NNBSP = " "


def test_pt_to_mm_constant(record):
    # 1 pt = 1/72 inch = 25.4/72 mm = 0.352777... mm
    record("PT_TO_MM", 25.4 / 72.0, u.PT_TO_MM, 0.0, unit="mm/pt")
    assert u.PT_TO_MM == 0.35277777777777775
    assert u.mm_to_pt(u.pt_to_mm(123.456)) == pytest.approx(123.456, rel=1e-15)


def test_px_per_pt_at_100_percent():
    # 100 % = 96 logical px per inch -> 96/72 px per pt
    assert u.px_per_pt(1.0) == 96.0 / 72.0
    assert u.px_per_pt(2.0) == 2 * 96.0 / 72.0


@pytest.mark.parametrize(
    "unc, expected",
    [
        (13.0, 0),  # 8 700 mm +- 13 mm -> integer mm
        (0.187, 2),  # leading 1 -> two significant figures -> 0.19
        (0.25, 2),
        (0.29, 2),
        (0.3, 1),  # leading 3 -> one significant figure (float trap: 0.3/0.1 = 2.999...)
        (0.37, 1),
        (0.99, 1),
        (1.0, 1),
        (9.9, 0),
        (130.0, -1),  # round to tens
        (0.0001, 5),
        (2.0e-7, 8),
    ],
)
def test_decimals_for_uncertainty(unc, expected):
    assert u.decimals_for_uncertainty(unc) == expected


@pytest.mark.parametrize("bad", [0.0, -1.0, math.inf, math.nan])
def test_decimals_rejects_bad(bad):
    with pytest.raises(ValueError):
        u.decimals_for_uncertainty(bad)


@pytest.mark.parametrize(
    "v, d, expected",
    [(0.187, 2, 0.19), (0.3, 1, 0.3), (12.01, 0, 13.0), (0.1, 1, 0.1), (131.0, -1, 140.0), (130.0, -1, 130.0)],
)
def test_round_up_never_understates(v, d, expected):
    assert u.round_up(v, d) == pytest.approx(expected, abs=1e-12)
    assert u.round_up(v, d) >= v - 1e-12


@pytest.mark.parametrize(
    "v, d, expected",
    [
        (8700.0, 0, f"8{NNBSP}700"),
        (87.0, 2, "87.00"),
        (87.0, 1, "87.0"),
        (2.675, 2, "2.68"),  # decimal half rounds away from zero
        (-0.004, 2, "0.00"),  # no negative zero
        (12345.6, -1, f"12{NNBSP}350"),
        (113100.0, 0, f"113{NNBSP}100"),
    ],
)
def test_format_number(v, d, expected):
    assert u.format_number(v, d) == expected


def test_format_with_uncertainty_example_from_spec():
    vt, ut, d = u.format_with_uncertainty(8700.0, 13.0)
    assert (vt, ut, d) == (f"8{NNBSP}700", "13", 0)


def test_user_setting_can_only_reduce_decimals():
    assert u.effective_decimals(0.187, user_max=5) == 2  # cannot exceed uncertainty
    assert u.effective_decimals(0.187, user_max=1) == 1  # may be fewer
    assert u.effective_decimals(None, user_max=None, fallback=2) == 2


@pytest.mark.parametrize(
    "w, h, name",
    [(841.0, 594.0, "A1"), (594.0, 841.0, "A1"), (420.0, 297.0, "A3"), (1189.0, 841.0, "A0"), (210.0, 297.0, "A4")],
)
def test_nearest_iso(w, h, name):
    assert u.nearest_iso_size(w, h)[0] == name


def test_nearest_iso_none_for_odd_sizes():
    assert u.nearest_iso_size(500.0, 500.0) is None


def test_length_units():
    assert u.LengthUnit.M.from_mm(8700.0) == 8.7
    assert u.LengthUnit.INCH.to_mm(1.0) == 25.4
