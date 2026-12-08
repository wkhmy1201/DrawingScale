import math

import numpy as np
import pytest

from drawingscale.core.affine import (
    Affine2D,
    SingularTransformError,
    page_rotation,
    rotated_size,
)


def test_identity():
    assert Affine2D.identity().apply(3.5, -2.0) == (3.5, -2.0)


def test_then_order_is_first_self_then_other():
    t = Affine2D.translation(1.0, 2.0).then(Affine2D.scaling(3.0))
    assert t.apply(1.0, 1.0) == ((1.0 + 1.0) * 3.0, (1.0 + 2.0) * 3.0)
    t2 = Affine2D.scaling(3.0).then(Affine2D.translation(1.0, 2.0))
    assert t2.apply(1.0, 1.0) == (1.0 * 3.0 + 1.0, 1.0 * 3.0 + 2.0)


def test_then_matches_matrix_product():
    a = Affine2D(1.5, 0.25, -0.75, 2.0, 10.0, -3.0)
    b = Affine2D(0.0, 1.0, -1.0, 0.0, 842.0, 0.0)
    np.testing.assert_allclose(a.then(b).matrix, a.matrix @ b.matrix, rtol=0, atol=1e-12)


def test_inverse_closed_form_vs_numpy():
    a = Affine2D(1.333, 0.1, -0.2, 0.9, 1234.5, -987.25)
    np.testing.assert_allclose(a.inverse().matrix, np.linalg.inv(a.matrix), rtol=1e-13, atol=1e-10)
    np.testing.assert_allclose(a.then(a.inverse()).matrix, np.eye(3), atol=1e-12)


def test_apply_inverse_roundtrip():
    a = Affine2D(85.3333, 0.0, 0.0, 85.3333, -150000.25, 2500.5)
    x, y = 1234.5678, 1683.7795
    vx, vy = a.apply(x, y)
    bx, by = a.apply_inverse(vx, vy)
    assert abs(bx - x) < 1e-11 and abs(by - y) < 1e-11


def test_singular_raises():
    with pytest.raises(SingularTransformError):
        Affine2D(1.0, 2.0, 2.0, 4.0, 0.0, 0.0).inverse()
    with pytest.raises(SingularTransformError):
        Affine2D(0.0, 0.0, 0.0, 0.0, 0.0, 0.0).apply_inverse(1.0, 1.0)


def test_rejects_non_finite():
    with pytest.raises(ValueError):
        Affine2D(math.nan)


def test_apply_many_matches_apply():
    a = Affine2D(0.0, 1.0, -1.0, 0.0, 842.0, 0.0)
    pts = np.array([[0.0, 0.0], [595.0, 842.0], [10.5, 20.25]])
    out = a.apply_many(pts)
    for p, o in zip(pts, out):
        assert tuple(o) == a.apply(*p)


# MuPDF JM_rotate_page_matrix: 90 -> (0,1,-1,0,h,0); 180 -> (-1,0,0,-1,w,h); 270 -> (0,-1,1,0,0,w)
W, H = 595.0, 842.0


@pytest.mark.parametrize(
    "rot, corner, expected",
    [
        (0, (0.0, 0.0), (0.0, 0.0)),
        (90, (0.0, 0.0), (H, 0.0)),  # top-left goes to top-right (clockwise)
        (90, (W, H), (0.0, W)),
        (180, (0.0, 0.0), (W, H)),
        (270, (0.0, 0.0), (0.0, W)),
        (270, (W, 0.0), (0.0, 0.0)),
    ],
)
def test_page_rotation_corners(rot, corner, expected):
    assert page_rotation(rot, W, H).apply(*corner) == expected


@pytest.mark.parametrize("rot", [0, 90, 180, 270])
def test_page_rotation_maps_page_onto_rotated_rect(rot):
    r = page_rotation(rot, W, H)
    wr, hr = rotated_size(rot, W, H)
    corners = [r.apply(x, y) for x in (0.0, W) for y in (0.0, H)]
    xs = sorted(c[0] for c in corners)
    ys = sorted(c[1] for c in corners)
    assert (xs[0], xs[-1], ys[0], ys[-1]) == (0.0, wr, 0.0, hr)
    assert r.is_axis_aligned()


def test_bad_rotation():
    with pytest.raises(ValueError):
        page_rotation(45, W, H)
