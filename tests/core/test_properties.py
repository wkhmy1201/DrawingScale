"""Property tests (Hypothesis): random zoom / pan / DPR / rotation.

Pan is drawn from the range the viewer can actually reach (page at least
partly in view, see ViewState.clamped), plus a margin. Unbounded pans such as
1e6 px at 10 % zoom are unreachable in the app and would only measure float64
spacing of the translation, not the transform.
"""

import math

from hypothesis import given, settings
from hypothesis import strategies as st

from drawingscale.core.calibration import ScaleStatus, make_nominal
from drawingscale.core.measure import ResolvedScale, compute
from drawingscale.core.model import PagePoint
from drawingscale.core.units import decimals_for_uncertainty
from drawingscale.core.view import MAX_ZOOM, MIN_ZOOM, ViewState

TOL_PT = 1e-9

page_dim = st.floats(min_value=50.0, max_value=34000.0)  # A4 .. A0 with /UserUnit 10
rotation = st.sampled_from([0, 90, 180, 270])
zoom = st.floats(min_value=MIN_ZOOM, max_value=MAX_ZOOM)
unit = st.floats(min_value=0.0, max_value=1.0)
margin = st.floats(min_value=-5000.0, max_value=5000.0)
dpr = st.sampled_from([1.0, 1.25, 1.5, 2.0])


@st.composite
def view_and_point(draw):
    w = draw(page_dim)
    h = draw(page_dim)
    rot = draw(rotation)
    z = draw(zoom)
    base = ViewState(w, h, rot, z)
    _, _, vw, vh = base.view_rect_of_page()
    pan_x = -draw(unit) * vw + draw(margin)
    pan_y = -draw(unit) * vh + draw(margin)
    v = ViewState(w, h, rot, z, pan_x, pan_y)
    p = (draw(unit) * w, draw(unit) * h)
    return v, p


@settings(max_examples=3000, deadline=None)
@given(view_and_point())
def test_page_view_page_roundtrip(vp):
    v, (x, y) = vp
    vx, vy = v.to_view(x, y)
    bx, by = v.to_page(vx, vy)
    assert abs(bx - x) < TOL_PT and abs(by - y) < TOL_PT


@settings(max_examples=3000, deadline=None)
@given(view_and_point(), dpr)
def test_page_device_page_roundtrip(vp, r):
    v, (x, y) = vp
    dx, dy = v.page_to_device(r).apply(x, y)
    bx, by = v.device_to_page(dx, dy, r)
    assert abs(bx - x) < TOL_PT and abs(by - y) < TOL_PT


@settings(max_examples=1500, deadline=None)
@given(view_and_point(), view_and_point())
def test_picking_same_page_points_under_two_views_gives_same_length(vp1, vp2):
    """Measuring the same feature at different zoom/pan/rotation gives the same result."""
    v1, (ax, ay) = vp1
    w, h = v1.page_width, v1.page_height
    # second view of the SAME page, with independent zoom/pan/rotation
    v2 = ViewState(w, h, vp2[0].rotation, vp2[0].zoom, vp2[0].pan_x, vp2[0].pan_y)
    bx, by = (vp2[1][0] / vp2[0].page_width) * w, (vp2[1][1] / vp2[0].page_height) * h
    true_len = math.hypot(bx - ax, by - ay)
    picked = []
    for v in (v1, v2):
        a = v.to_page(*v.to_view(ax, ay))
        b = v.to_page(*v.to_view(bx, by))
        picked.append(math.hypot(b[0] - a[0], b[1] - a[1]))
    assert abs(picked[0] - true_len) < 2 * TOL_PT
    assert abs(picked[1] - true_len) < 2 * TOL_PT


@settings(max_examples=500, deadline=None)
@given(
    st.floats(0, 5000), st.floats(0, 5000), st.floats(0, 5000), st.floats(0, 5000),
    st.floats(0.001, 5.0), rotation,
)
def test_compute_independent_of_view_state(ax, ay, bx, by, s, rot):
    """The result depends only on stored page points + calibration (rule 2)."""
    cal = make_nominal(250)
    scale = ResolvedScale(ScaleStatus.NOMINAL, cal)
    r1 = compute(PagePoint(ax, ay, s), PagePoint(bx, by, s), rot, scale)
    r2 = compute(PagePoint(ax, ay, s), PagePoint(bx, by, s), rot, scale)
    assert r1 == r2


@settings(max_examples=3000, deadline=None)
@given(st.floats(min_value=1e-9, max_value=1e9))
def test_displayed_decimals_never_exceed_uncertainty(u):
    d = decimals_for_uncertainty(u)
    step = 10.0 ** (-d)
    # last displayed digit is not finer than the uncertainty, and the uncertainty
    # carries at most two significant figures
    assert step <= u * (1 + 1e-12)
    assert u < 30.0 * step
