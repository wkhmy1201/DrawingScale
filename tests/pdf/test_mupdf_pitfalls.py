"""Regression tests locking PyMuPDF coordinate behaviour (task book section 4.2).

These tests talk to PyMuPDF directly on purpose: they document what the
installed version actually does. If an upgrade changes any of this, these tests
fail and the backend must be re-checked before the upgrade is accepted.
"""

from __future__ import annotations

import tempfile
from pathlib import Path

import numpy as np
import pymupdf
import pytest

from drawingscale.core.affine import Affine2D, page_rotation
from tests.make_reference import PdfWriter, load_truth

VERSION = f"PyMuPDF {pymupdf.__version__} / MuPDF {pymupdf.mupdf_version}"


def test_installed_versions_are_the_pinned_ones():
    assert pymupdf.__version__ == "2.2"
    assert pymupdf.mupdf_version == "1.28.6"


def _drawn_lines(page):
    out = []
    for d in page.get_drawings():
        for it in d["items"]:
            if it[0] == "l":
                out.append(((it[1].x, it[1].y), (it[2].x, it[2].y)))
    return out


@pytest.fixture(scope="module")
def geometry(reference_pdfs):
    pdf = reference_pdfs["geometry"]
    doc = pymupdf.open(pdf)
    yield doc, load_truth(pdf)
    doc.close()


# ----------------------------------------------------------------------------- pit 1: UserUnit
def test_pit1_userunit_in_rect_and_drawings_not_in_mediabox(geometry, record):
    doc, truth = geometry
    checked = 0
    for tp in truth["pages"]:
        if tp["user_unit"] != 10.0:
            continue
        page = doc[tp["index"]]
        w, h = tp["unrotated_size_pt"]
        rw, rh = (h, w) if tp["rotation"] in (90, 270) else (w, h)
        # page.rect: UserUnit applied (rotated rectangle)
        assert (page.rect.width, page.rect.height) == (rw, rh)
        # page.mediabox: raw user units, NOT multiplied
        mb = tp["mediabox_user"]
        assert page.mediabox.width == pytest.approx(mb[2] - mb[0], abs=1e-3)
        assert page.mediabox.width < page.rect.width / 5
        checked += 1
    assert checked == 32
    # get_drawings(): UserUnit applied
    tp = next(p for p in truth["pages"] if p["user_unit"] == 10.0 and p["paper"] == "A1")
    lines = _drawn_lines(doc[tp["index"]])
    L = tp["lines"][-1]
    (ax, ay), (bx, by) = lines[len(tp["lines"]) - 1]
    record(
        "UU10 get_drawings A.x", L["a_page"][0], ax, 1e-3, unit="pt",
        file="ref_geometry.pdf", page=tp["index"], cond=tp["name"], lib=VERSION,
    )
    record("UU10 get_drawings B.y", L["b_page"][1], by, 1e-3, unit="pt", page=tp["index"], cond=tp["name"])


# ----------------------------------------------------------------------------- pit 2: float32
def test_pit2_page_box_is_float32():
    w = PdfWriter()
    w.add_page([0, 0, 1683.78, 2383.937], [0, 0, 1683.78, 2383.937], 0, 1.0, "")
    p = Path(tempfile.mkdtemp()) / "a1.pdf"
    w.save(p)
    with pymupdf.open(p) as d:
        y1 = d[0].rect.y1
    assert y1 == float(np.float32(2383.937)) == 2383.93701171875
    assert y1 != 2383.937


def test_pit2_matrix_inverse_is_float32_ours_is_float64(record):
    s = 64 * 96 / 72  # 6400 % zoom
    m = pymupdf.Matrix(s, 0, 0, s, -150000.25, 2500.5)
    x, y = 1234.5678, 1683.7795
    v = pymupdf.Point(x, y) * m
    back = v * ~m
    err_mupdf = max(abs(back.x - x), abs(back.y - y))
    a = Affine2D(s, 0, 0, s, -150000.25, 2500.5)
    bx, by = a.apply_inverse(*a.apply(x, y))
    err_ours = max(abs(bx - x), abs(by - y))
    assert 1e-6 < err_mupdf < 1e-3  # ~1e-4 pt, as the task book says
    record("float64 roundtrip @6400%", x, x + err_ours, 1e-9, unit="pt", lib=VERSION)


# ----------------------------------------------------------------------------- pit 3 + 4
@pytest.mark.parametrize("crop", [False, True])
@pytest.mark.parametrize("rot", [0, 90, 180, 270])
def test_pit3_pit4_drawings_unrotated_and_relative_to_cropbox(geometry, record, rot, crop):
    doc, truth = geometry
    worst = 0.0
    n = 0
    for tp in truth["pages"]:
        if tp["rotation"] != rot or tp["crop_offset"] != crop:
            continue
        page = doc[tp["index"]]
        assert (page.rect.x0, page.rect.y0) == (0.0, 0.0)
        lines = _drawn_lines(page)
        for k, L in enumerate(tp["lines"]):
            (ax, ay), (bx, by) = lines[k]
            for got, exp in ((ax, L["a_page"][0]), (ay, L["a_page"][1]), (bx, L["b_page"][0]), (by, L["b_page"][1])):
                worst = max(worst, abs(got - exp))
                n += 1
    record(
        f"max |get_drawings - truth| over {n} coords", 0.0, worst, 1e-3, unit="pt",
        file="ref_geometry.pdf", rotation=rot, cropbox_offset=crop, lib=VERSION,
    )


# ----------------------------------------------------------------------------- pit 5 (new)
def test_pit5_rotation_matrix_ignores_userunit(geometry):
    """PyMuPDF's rotation_matrix uses the raw CropBox size (no /UserUnit)."""
    doc, truth = geometry
    bad = good = 0
    for tp in truth["pages"]:
        if tp["rotation"] == 0:
            continue
        page = doc[tp["index"]]
        w, h = tp["unrotated_size_pt"]
        ours = page_rotation(tp["rotation"], w, h).to_tuple()
        theirs = tuple(page.rotation_matrix)
        if tp["user_unit"] == 10.0:
            assert theirs != ours
            # translation off by exactly the UserUnit factor
            t_ours = max(abs(ours[4]), abs(ours[5]))
            t_theirs = max(abs(theirs[4]), abs(theirs[5]))
            assert t_ours == pytest.approx(10.0 * t_theirs, rel=1e-6)
            bad += 1
        else:
            assert theirs == ours
            good += 1
    assert bad == 24 and good == 24


# ----------------------------------------------------------------------------- render alignment
def test_render_alignment_uses_our_rotation(geometry, record):
    """Rendered marks appear exactly where our float64 transform predicts.

    Renders a small clip around each blue cross at 8 device px / pt and locates
    its centre in the image. Covers all sizes, rotations, UserUnit 1/10, CropBox
    offsets - i.e. also the pages where PyMuPDF's rotation_matrix is wrong.
    """
    from tests.imaging import cross_center_px, to_array

    doc, truth = geometry
    scale = 8.0
    worst = 0.0
    n = 0
    for tp in truth["pages"]:
        page = doc[tp["index"]]
        w, h = tp["unrotated_size_pt"]
        R = page_rotation(tp["rotation"], w, h)
        for mk in tp["marks"]:
            qx, qy = R.apply(*mk["page"])  # rotated page pt
            half = 17.0
            pix = page.get_pixmap(
                matrix=pymupdf.Matrix(scale, scale),
                clip=pymupdf.Rect(qx - half, qy - half, qx + half, qy + half),
                alpha=False,
            )
            img = to_array(pix.samples, pix.width, pix.height, pix.stride)
            cx, cy = cross_center_px(img)
            gx = (pix.x + cx) / scale
            gy = (pix.y + cy) / scale
            worst = max(worst, abs(gx - qx), abs(gy - qy))
            n += 1
    # pit 5: rasterisation puts features within +-0.5 render pixel of the truth
    record(
        f"max render offset over {n} marks (64 pages)", 0.0, worst, 0.5 / scale, unit="pt",
        file="ref_geometry.pdf", render_scale=scale, lib=VERSION,
    )
    record(
        "same, in render pixels", 0.0, worst * scale, 0.5, unit="px",
        file="ref_geometry.pdf", render_scale=scale,
    )


def test_displaylist_render_equals_page_render(geometry):
    doc, truth = geometry
    for idx in (5, 7, 47):  # rotated, with/without UserUnit and CropBox offset
        page = doc[idx]
        clip = pymupdf.Rect(100.25, 50.5, 400.75, 300.125)
        m = pymupdf.Matrix(3.0, 3.0)
        a = page.get_pixmap(matrix=m, clip=clip, alpha=False)
        b = page.get_displaylist().get_pixmap(matrix=m, clip=clip, alpha=False)
        assert (a.x, a.y, a.width, a.height) == (b.x, b.y, b.width, b.height)
        assert a.samples == b.samples
