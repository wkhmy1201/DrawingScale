"""PageView: what is drawn on screen lines up with the page coordinates we compute."""

from __future__ import annotations

import pytest
from PySide6.QtCore import QPointF

from drawingscale.app.viewer import PageView
from drawingscale.core.view import MAX_ZOOM, MIN_ZOOM
from drawingscale.pdf.mupdf_backend import MupdfBackend
from tests.gui.helpers import find_mark_on_screen, wait_exact
from tests.make_reference import load_truth

pytestmark = pytest.mark.gui


@pytest.fixture
def view(qtbot, reference_pdfs):
    v = PageView()
    qtbot.addWidget(v)
    v.resize(900, 700)
    v.show()
    backend = MupdfBackend()
    doc = backend.open(reference_pdfs["geometry"])
    v.set_document(backend, doc)
    yield v, doc, load_truth(reference_pdfs["geometry"])
    v.close_document()
    doc.close()


def test_fit_and_zoom_limits(view):
    v, doc, _ = view
    v.fit()
    x, y, w, h = v.state.view_rect_of_page()
    assert w <= v.width() and h <= v.height()
    v.zoom_to(1000)
    assert v.state.zoom == MAX_ZOOM
    v.zoom_to(0.0001)
    assert v.state.zoom == MIN_ZOOM


def test_pan_is_snapped_to_device_pixels(view):
    v, _, _ = view
    v.zoom_to(3.0)
    v.pan_by(10.3, -7.77)
    d = v.dpr()
    assert v.state.pan_x * d == round(v.state.pan_x * d)
    assert v.state.pan_y * d == round(v.state.pan_y * d)


def test_page_switch_uses_each_pages_geometry(view):
    v, doc, truth = view
    for idx in (0, 5, 7, 47, 63):
        v.set_page(idx)
        info = doc.page_info(idx)
        assert (v.state.page_width, v.state.page_height, v.state.rotation) == (info.width, info.height, info.rotation)


@pytest.mark.parametrize("idx", [0, 5, 7, 14, 21, 38, 47, 55, 61])
@pytest.mark.parametrize("zoom", [0.5, 2.0, 8.0])
def test_screen_alignment_and_pick(qtbot, view, record, idx, zoom):
    """Mark seen on screen -> picked page point agrees with the truth.

    Error budget: rasterisation (<= 0.5 device px) + detection; must be well
    inside the pointing uncertainty sigma_p = 0.5 logical px.
    """
    v, doc, truth = view
    tp = truth["pages"][idx]
    v.set_page(idx)
    mk = tp["marks"][0]
    # centre the mark in the window at the requested zoom
    v.zoom_to(zoom)
    vp = v.page_to_view(*mk["page"])
    v.pan_by(v.width() / 2 - vp.x(), v.height() / 2 - vp.y())
    wait_exact(qtbot, v)
    expected = v.page_to_view(*mk["page"])
    seen = find_mark_on_screen(v, expected)
    p = v.pick(seen)
    assert p is not None
    tol = v.state.pick_sigma_pt  # 0.5 logical px in pt
    cond = dict(file="ref_geometry.pdf", page=idx, rotation=tp["rotation"], uu=tp["user_unit"],
                zoom=f"{zoom * 100:g}%", dpr=v.dpr())
    record("screen mark -> page x", mk["page"][0], p.x, tol, unit="pt", **cond)
    record("screen mark -> page y", mk["page"][1], p.y, tol, unit="pt", **cond)


def test_pick_refused_while_rendering(view):
    v, _, _ = view
    v.zoom_to(40.0)  # new tiles needed; not painted yet
    v._exact = False
    assert v.pick(QPointF(10, 10)) is None
