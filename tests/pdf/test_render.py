from __future__ import annotations

import threading

import pytest

from drawingscale.core.affine import page_rotation
from drawingscale.pdf.mupdf_backend import MupdfBackend
from drawingscale.pdf.render import TILE_PX, TileKey, TileRenderer, tiles_for_view
from tests.imaging import cross_center_px, to_array
from tests.make_reference import load_truth


def test_tiles_for_view_covers_visible_area():
    keys = tiles_for_view(0, 2.0, 3000.0, 2000.0, -100.0, 700.0, 1100.0, 1300.0)
    assert {(k.tx, k.ty) for k in keys} == {(0, 1), (1, 1), (2, 1), (0, 2), (1, 2), (2, 2)}
    assert tiles_for_view(0, 2.0, 3000.0, 2000.0, 5000.0, 0.0, 6000.0, 100.0) == []


def test_tile_clip():
    k = TileKey(0, 4.0, 2, 3)
    assert k.clip() == (2 * TILE_PX / 4.0, 3 * TILE_PX / 4.0, 3 * TILE_PX / 4.0, 4 * TILE_PX / 4.0)


def test_renderer_renders_and_places_tiles(reference_pdfs, record):
    pdf = reference_pdfs["geometry"]
    truth = load_truth(pdf)
    ready = []
    done = threading.Event()

    def on_ready(k):
        ready.append(k)
        done.set()

    r = TileRenderer(MupdfBackend(), pdf, on_ready=on_ready)
    try:
        tp = next(p for p in truth["pages"] if p["rotation"] == 90 and p["user_unit"] == 10.0 and p["crop_offset"])
        w, h = tp["unrotated_size_pt"]
        R = page_rotation(tp["rotation"], w, h)
        scale = 3.0
        mk = tp["marks"][0]
        qx, qy = R.apply(*mk["page"])
        key = TileKey(tp["index"], scale, int(qx * scale // TILE_PX), int(qy * scale // TILE_PX))
        r.request([key])
        assert r.wait_idle(20)
        img = r.get(key)
        assert img is not None and key in ready
        # the tile origin is (very nearly) the requested grid position
        assert abs(img.x0 - key.tx * TILE_PX) <= 1 and abs(img.y0 - key.ty * TILE_PX) <= 1
        # the mark inside the tile is where the math says (within half a device pixel)
        arr = to_array(img.samples, img.width, img.height, img.stride)
        lx = int(qx * scale) - img.x0
        ly = int(qy * scale) - img.y0
        sub = arr[max(0, ly - 40): ly + 40, max(0, lx - 40): lx + 40]
        cx, cy = cross_center_px(sub)
        gx = (img.x0 + max(0, lx - 40) + cx) / scale
        gy = (img.y0 + max(0, ly - 40) + cy) / scale
        record("tile mark x", qx, gx, 0.5 / scale, unit="pt", page=tp["name"], render_scale=scale)
        record("tile mark y", qy, gy, 0.5 / scale, unit="pt", page=tp["name"], render_scale=scale)
    finally:
        r.close()
    assert r.error is None


def test_renderer_newer_request_replaces_pending(reference_pdfs):
    r = TileRenderer(MupdfBackend(), reference_pdfs["geometry"])
    try:
        r.request([TileKey(0, 1.0, tx, 0) for tx in range(50)])
        r.request([TileKey(1, 1.0, 0, 0)])
        assert r.wait_idle(20)
        assert r.get(TileKey(1, 1.0, 0, 0)) is not None
    finally:
        r.close()
