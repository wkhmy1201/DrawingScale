import pytest

from drawingscale.core.view import MAX_ZOOM, MIN_ZOOM, ViewState

A1_W, A1_H = 2383.937, 1683.78  # A1 landscape in pt (841 x 594 mm)


def test_page_to_view_at_100_percent():
    v = ViewState(595.0, 842.0, zoom=1.0)
    assert v.to_view(72.0, 72.0) == (96.0, 96.0)  # 1 inch -> 96 logical px


def test_rotation_in_chain():
    v = ViewState(595.0, 842.0, rotation=90, zoom=1.0)
    # unrotated top-left (0,0) is displayed at the top-right of the rotated page
    assert v.to_view(0.0, 0.0) == pytest.approx((842.0 * 96 / 72, 0.0), rel=1e-15, abs=0)


def test_zoom_clamped():
    assert ViewState(100, 100, zoom=0.001).zoom == MIN_ZOOM
    assert ViewState(100, 100, zoom=1000).zoom == MAX_ZOOM


def test_zoom_about_keeps_point_under_cursor():
    v = ViewState(A1_W, A1_H, zoom=1.0, pan_x=10, pan_y=20)
    p = v.to_page(400.0, 300.0)
    v2 = v.with_zoom_about(400.0, 300.0, 16.0)
    p2 = v2.to_page(400.0, 300.0)
    assert p2 == pytest.approx(p, abs=1e-9)


def test_fit_centres_page():
    v = ViewState(A1_W, A1_H).fitted(1200, 800, margin_px=0)
    x, y, w, h = v.view_rect_of_page()
    assert x + w / 2 == pytest.approx(600) and y + h / 2 == pytest.approx(400)
    assert w <= 1200 + 1e-9 and h <= 800 + 1e-9


def test_pick_sigma():
    assert ViewState(100, 100, zoom=1.0).pick_sigma_pt == 0.375
    assert ViewState(100, 100, zoom=2.0).pick_sigma_pt == 0.1875


def test_clamped_keeps_page_visible():
    v = ViewState(A1_W, A1_H, zoom=1.0, pan_x=1e7, pan_y=-1e7).clamped(800, 600)
    x, y, w, h = v.view_rect_of_page()
    assert x <= 800 - 48 and x + w >= 48
    assert y <= 600 - 48 and y + h >= 48


def test_device_scale():
    v = ViewState(595.0, 842.0, zoom=1.0)
    assert v.page_to_device(2.0).apply(72.0, 0.0) == (192.0, 0.0)
    assert v.render_scale(1.5) == 2.0
