import math

import pytest

from drawingscale.core.calibration import (
    COVERAGE_K,
    Calibration,
    Method,
    ReferenceLine,
    Region,
    ScaleStatus,
    check_nominal,
    k_to_n,
    make_known_distance,
    make_nominal,
    make_not_to_scale,
    nominal_k,
    resolve_zone,
    verify_nominal,
    zone_of,
)
from drawingscale.core.model import PagePoint, RectPt
from drawingscale.core.units import PT_TO_MM


def paper_pt(real_mm: float, n: float, print_factor: float = 1.0) -> float:
    """Page-point length of a real distance drawn at 1:n, optionally reduced."""
    return real_mm / n / (25.4 / 72.0) * print_factor


def test_k_for_1_to_100_hand_value(record):
    # k = N * 25.4/72 = 100 * 0.352777... = 35.27777... mm/pt
    record("k(1:100)", 35.277777777777777, nominal_k(100), 1e-12, unit="mm/pt")
    assert k_to_n(nominal_k(100)) == pytest.approx(100.0, rel=1e-15)


def test_87mm_paper_at_1_to_100_is_8700mm(record):
    length_pt = 87.0 / PT_TO_MM
    record("87 mm @1:100", 8700.0, nominal_k(100) * length_pt, 1e-9)


@pytest.mark.parametrize("bad", [0, -100, math.inf, math.nan])
def test_nominal_k_rejects_bad(bad):
    with pytest.raises(ValueError):
        nominal_k(bad)


def test_known_distance_recovers_scale(record):
    for n in (250.0, 300.0):
        l = paper_pt(113100.0, n)
        ref = ReferenceLine(PagePoint(100.0, 200.0), PagePoint(100.0 + l, 200.0), 113100.0)
        record(f"113100 grid -> 1:{n:g}", n, ref.derived_n, 1e-9 * n, unit="1:N")
        cal = make_known_distance(ref, nominal_n=n)
        assert cal.status is ScaleStatus.VERIFIED
        # other grid spans from the same calibration
        record(f"8700 bay @1:{n:g}", 8700.0, cal.k_mm_per_pt * paper_pt(8700.0, n), 1e-9)
        record(f"69600 (8 bays) @1:{n:g}", 69600.0, cal.k_mm_per_pt * paper_pt(69600.0, n), 1e-8)


def test_u_k_formula_hand_value():
    # l_cal = 1000 pt, s = 0.375 pt each, L_known = 100000 mm +- 10 mm
    ref = ReferenceLine(PagePoint(0, 0, 0.375), PagePoint(1000, 0, 0.375), 100000.0, 10.0)
    expected = math.sqrt(2 * 0.375**2 / 1000.0**2 + (10.0 / 100000.0) ** 2)
    assert ref.u_k == pytest.approx(expected, rel=1e-15)
    # hand: sqrt(0.28125e-6 + 0.01e-6) = sqrt(29.125) * 1e-4 = 5.396758e-4
    assert expected == pytest.approx(5.396758e-4, rel=1e-6)


def test_reduced_print_detected_spec_test_6(record):
    """50 % print, title block says 1:100, calibrate with 8700 -> must report 1:200, +100 %."""
    l = paper_pt(8700.0, 100.0, print_factor=0.5)
    ref = ReferenceLine(PagePoint(50, 50, 0.1875), PagePoint(50 + l, 50, 0.1875), 8700.0)
    cal = make_known_distance(ref, nominal_n=100.0)
    record("50% print: derived N", 200.0, cal.effective_n, 1e-9, unit="1:N")
    record("50% print: deviation", 1.0, cal.deviation_from_nominal, 1e-12, unit="ratio")
    chk = check_nominal(100.0, ref)
    assert not chk.passed
    record("50% print: check derived N", 200.0, chk.derived_n, 1e-9, unit="1:N")


def test_70_7_percent_print():
    f = 1.0 / math.sqrt(2.0)
    l = paper_pt(113100.0, 250.0, print_factor=f)
    ref = ReferenceLine(PagePoint(0, 0), PagePoint(l, 0), 113100.0)
    assert ref.derived_n == pytest.approx(250.0 / f, rel=1e-12)


def test_verify_nominal_pass_keeps_k_and_sets_u_k():
    nom = make_nominal(300)
    l = paper_pt(113100.0, 300.0)
    ref = ReferenceLine(PagePoint(0, 0, 0.1875), PagePoint(l, 0, 0.1875), 113100.0)
    v = verify_nominal(nom, ref)
    assert v.status is ScaleStatus.VERIFIED
    assert v.k_mm_per_pt == nom.k_mm_per_pt
    assert v.supersedes == nom.id and v.id != nom.id
    assert v.u_k == pytest.approx(math.hypot(ref.u_k, v.check.deviation), rel=1e-15)
    assert nom.status is ScaleStatus.NOMINAL  # original unchanged (immutable)


def test_verify_nominal_fail_stays_nominal():
    nom = make_nominal(100)
    l = paper_pt(8700.0, 100.0, print_factor=0.985)  # 1.5 % "fit to page" plot
    ref = ReferenceLine(PagePoint(0, 0, 0.1875), PagePoint(l, 0, 0.1875), 8700.0)
    v = verify_nominal(nom, ref)
    assert v.status is ScaleStatus.NOMINAL and v.u_k is None
    assert not v.check.passed
    assert abs(v.check.deviation) > COVERAGE_K * v.check.u_check


def test_verify_only_nominal():
    with pytest.raises(ValueError):
        verify_nominal(make_not_to_scale(), ReferenceLine(PagePoint(0, 0), PagePoint(1, 0), 1.0))


def test_reference_line_validation():
    with pytest.raises(ValueError):
        ReferenceLine(PagePoint(1, 1), PagePoint(1, 1), 100.0)
    with pytest.raises(ValueError):
        ReferenceLine(PagePoint(0, 0), PagePoint(1, 0), 0.0)
    with pytest.raises(ValueError):
        ReferenceLine(PagePoint(0, 0), PagePoint(1, 0), 10.0, -1.0)


def test_status_per_method():
    assert make_not_to_scale().status is ScaleStatus.NOT_TO_SCALE
    assert make_nominal(250).status is ScaleStatus.NOMINAL
    assert not ScaleStatus.NOT_TO_SCALE.shows_real_length
    assert not ScaleStatus.UNSET.shows_real_length
    assert not ScaleStatus.INVALID.shows_real_length
    assert ScaleStatus.NOMINAL.shows_real_length


def test_calibration_dict_roundtrip_is_exact():
    l = paper_pt(113100.0, 300.0)
    ref = ReferenceLine(PagePoint(1.1, 2.2, 0.3), PagePoint(1.1 + l, 2.2, 0.4), 113100.0, 5.0)
    for cal in (
        make_nominal(300),
        make_not_to_scale(),
        make_known_distance(ref, nominal_n=300),
        verify_nominal(make_nominal(300), ref),
    ):
        assert Calibration.from_dict(cal.to_dict()) == cal


# ----------------------------------------------------------------------------- regions
def R(id_, x0, y0, x1, y1, t="2026-01-01T00:00:00.000+00:00"):
    return Region(id_, RectPt(x0, y0, x1, y1), id_, t)


def test_zone_innermost_wins():
    outer = R("outer", 0, 0, 1000, 1000)
    inner = R("inner", 100, 100, 200, 200)
    assert zone_of([outer, inner], 150, 150).id == "inner"
    assert zone_of([outer, inner], 500, 500).id == "outer"
    assert zone_of([outer, inner], 2000, 2000) is None


def test_zone_tie_breaks_on_latest():
    a = R("a", 0, 0, 10, 10, "2026-01-01T00:00:00.000+00:00")
    b = R("b", 0, 0, 10, 10, "2026-02-01T00:00:00.000+00:00")
    assert zone_of([a, b], 5, 5).id == "b"
    assert zone_of([b, a], 5, 5).id == "b"


def test_resolve_zone_rules():
    site = R("site", 0, 0, 100, 100)
    detail = R("detail", 200, 0, 300, 100)
    p_site = PagePoint(10, 10)
    p_detail = PagePoint(210, 10)
    p_page = PagePoint(500, 500)
    assert resolve_zone([site, detail], p_site, PagePoint(90, 90)).region.id == "site"
    assert not resolve_zone([site, detail], p_site, p_detail).ok  # different regions
    assert not resolve_zone([site, detail], p_site, p_page).ok  # region vs page
    r = resolve_zone([site, detail], p_page, PagePoint(600, 600))
    assert r.ok and r.region is None  # both on page level


def test_region_boundary_is_inclusive():
    reg = R("r", 0, 0, 10, 10)
    assert zone_of([reg], 10.0, 0.0).id == "r"


def test_method_enum_values_stable():
    # stored in the database; must never change
    assert [m.value for m in Method] == ["nts", "nominal", "known_distance"]
    assert [s.value for s in ScaleStatus] == ["unset", "nts", "nominal", "verified", "invalid"]
