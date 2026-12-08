import math

import pytest

from drawingscale.core.calibration import (
    ReferenceLine,
    ScaleStatus,
    make_known_distance,
    make_nominal,
    make_not_to_scale,
)
from drawingscale.core.measure import (
    DEFAULT_PAPER_TOLERANCE_MM,
    ResolvedScale,
    compute,
    display_components,
)
from drawingscale.core.model import PagePoint
from drawingscale.core.view import ViewState

PT = 25.4 / 72.0  # mm per pt, written out independently of the code under test


def verified_1_to_100(u_k=1e-4):
    cal = make_nominal(100)
    from dataclasses import replace

    from drawingscale.core.calibration import Method

    # Build a "verified" calibration with a chosen u_k by going through a reference line
    # of exactly the nominal length, then override u_k for a clean hand calculation.
    ref = ReferenceLine(PagePoint(0, 0), PagePoint(8700.0 / 100.0 / PT, 0), 8700.0)
    kd = make_known_distance(ref, nominal_n=100)
    return replace(kd, u_k=u_k, k_mm_per_pt=100 * PT, method=Method.KNOWN_DISTANCE)


def test_spec_example_87mm_8700mm(record):
    cal = verified_1_to_100()
    s = 0.375  # pt, 100 % zoom: 0.5 px / (96/72 px/pt)
    a = PagePoint(100.0, 300.0, s)
    b = PagePoint(100.0 + 87.0 / PT, 300.0, s)
    r = compute(a, b, 0, ResolvedScale(ScaleStatus.VERIFIED, cal))
    record("paper length", 87.0, r.paper.value, 1e-12)
    record("paper dX", 87.0, r.paper_dx.value, 1e-12)
    record("paper dY", 0.0, r.paper_dy.value, 1e-12)
    record("real length", 8700.0, r.real.value, 1e-9)
    record("real dX", 8700.0, r.real_dx.value, 1e-9)
    record("real dY", 0.0, r.real_dy.value, 1e-12)
    # hand calculation of sigma(L_real):
    #   pointing: k * sqrt(2) * s = 35.27778 * 1.41421356 * 0.375 = 18.708867 mm
    #   scale:    8700 * 1e-4 = 0.87 mm
    #   sigma = sqrt(18.708867^2 + 0.87^2) = sqrt(350.7786) = 18.729083 mm
    #   U = 2 sigma = 37.458166 mm
    k = 100 * PT
    pointing = k * math.sqrt(2.0) * s
    assert pointing == pytest.approx(18.708867, rel=1e-6)
    sigma = math.sqrt(pointing**2 + 0.87**2)
    record("sigma(real)", sigma, r.real.sigma, 1e-12)
    record("U(real) k=2", 37.458166, r.real.expanded, 1e-5)
    assert r.scale_verified


def test_rotation_90_swaps_components():
    a = PagePoint(0.0, 0.0)
    b = PagePoint(30.0, 40.0)
    assert display_components(a, b, 0) == (30.0, 40.0)
    assert display_components(a, b, 90) == (40.0, 30.0)
    assert display_components(a, b, 180) == (30.0, 40.0)
    assert display_components(a, b, 270) == (40.0, 30.0)


@pytest.mark.parametrize(
    "scale, reason_part",
    [
        (ResolvedScale.unset(), "未设定"),
        (ResolvedScale(ScaleStatus.NOT_TO_SCALE, make_not_to_scale()), "不按比例"),
        (ResolvedScale(ScaleStatus.INVALID, None), "失效"),
        (ResolvedScale.blocked("A、B 不在同一比例区域"), "同一比例区域"),
    ],
)
def test_real_length_blocked(scale, reason_part):
    r = compute(PagePoint(0, 0, 0.1), PagePoint(100, 0, 0.1), 0, scale)
    assert r.real is None and r.real_dx is None and r.real_dy is None
    assert reason_part in r.real_blocked_reason
    assert r.paper.value == pytest.approx(100 * PT)  # paper length still shown


def test_nominal_shown_but_unverified():
    cal = make_nominal(250)
    r = compute(PagePoint(0, 0, 0.375), PagePoint(100, 0, 0.375), 0, ResolvedScale(ScaleStatus.NOMINAL, cal))
    assert r.real is not None and not r.scale_verified
    # unverified: only pointing uncertainty (scale uncertainty unknown)
    assert r.real.sigma == pytest.approx(250 * PT * math.sqrt(2) * 0.375, rel=1e-15)


def test_tolerance_03mm_fails_at_100_and_passes_at_200(record):
    """User requirement: expanded uncertainty on paper <= 0.3 mm."""
    cal = make_nominal(300)
    for zoom, expect in ((1.0, False), (1.5, True), (2.0, True)):
        s = ViewState(2383.937, 1683.78, zoom=zoom).pick_sigma_pt
        r = compute(PagePoint(0, 0, s), PagePoint(1000, 0, s), 0, ResolvedScale(ScaleStatus.NOMINAL, cal))
        # U_paper = 2 * sqrt(2) * (0.5 / (zoom*96/72)) * 25.4/72
        hand = 2 * math.sqrt(2) * (0.5 / (zoom * 96 / 72)) * PT
        record(f"U paper @zoom {zoom:g}", hand, r.paper_equiv_expanded_mm, 1e-15)
        assert r.within_tolerance is expect
    assert DEFAULT_PAPER_TOLERANCE_MM == 0.3


def test_tolerance_includes_scale_uncertainty():
    s = 0.1875
    l = 113100.0 / 300.0 / PT
    ref = ReferenceLine(PagePoint(0, 0, s), PagePoint(l, 0, s), 113100.0)
    cal = make_known_distance(ref, nominal_n=300)
    r = compute(PagePoint(0, 0, s), PagePoint(l, 0, s), 0, ResolvedScale(ScaleStatus.VERIFIED, cal))
    pointing_only = 2 * math.sqrt(2 * s * s) * PT
    assert r.paper_equiv_expanded_mm > pointing_only
    assert r.paper_equiv_expanded_mm == pytest.approx(2 * PT * math.sqrt(2 * s * s + (l * ref.u_k) ** 2))


def test_compute_is_deterministic():
    cal = make_nominal(75)
    args = (PagePoint(1.25, 2.5, 0.2), PagePoint(1000.125, 712.0625, 0.3), 90, ResolvedScale(ScaleStatus.NOMINAL, cal))
    assert compute(*args) == compute(*args)
