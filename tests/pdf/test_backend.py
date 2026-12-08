"""MupdfBackend honours the PdfBackend coordinate contract on all reference pages."""

from __future__ import annotations

import pytest

from drawingscale.core.affine import page_rotation
from drawingscale.pdf.backend import file_sha256
from drawingscale.pdf.mupdf_backend import MupdfBackend
from tests.imaging import cross_center_px, to_array
from tests.make_reference import load_truth


@pytest.fixture(scope="module")
def opened(reference_pdfs):
    pdf = reference_pdfs["geometry"]
    doc = MupdfBackend().open(pdf)
    yield doc, load_truth(pdf)
    doc.close()


def test_page_info_size_rotation_userunit(opened):
    doc, truth = opened
    assert doc.page_count == len(truth["pages"]) == 64
    for tp in truth["pages"]:
        info = doc.page_info(tp["index"])
        assert (info.width, info.height) == tuple(tp["unrotated_size_pt"])
        assert info.rotation == tp["rotation"]
        assert info.user_unit == tp["user_unit"]
        # MuPDF reports box numbers with ~7 significant digits (float32 printing),
        # so the "raw" boxes are only used to detect changes, not for geometry.
        assert info.cropbox_raw == pytest.approx(tuple(tp["cropbox_user"]), abs=1e-3)
        assert info.mediabox_raw == pytest.approx(tuple(tp["mediabox_user"]), abs=1e-3)


def test_geometry_signature_differs_between_pages(opened):
    doc, _ = opened
    sigs = {doc.page_info(i).geometry.signature() for i in range(doc.page_count)}
    assert len(sigs) > 16


def test_sha256(opened, reference_pdfs):
    doc, _ = opened
    assert doc.sha256 == file_sha256(reference_pdfs["geometry"])
    assert len(doc.sha256) == 64


def test_line_segments_match_truth(opened):
    doc, truth = opened
    for tp in truth["pages"][::7]:
        segs = doc.line_segments(tp["index"])
        for k, L in enumerate(tp["lines"]):
            assert segs[k] == pytest.approx((*L["a_page"], *L["b_page"]), abs=1e-3)


@pytest.mark.parametrize("scale", [0.5, 1.0, 4.0, 8.0 * 1.25])
def test_backend_render_alignment(opened, record, scale):
    doc, truth = opened
    worst = 0.0
    for tp in truth["pages"][::3]:
        info = doc.page_info(tp["index"])
        R = page_rotation(info.rotation, info.width, info.height)
        for mk in tp["marks"]:
            qx, qy = R.apply(*mk["page"])
            img = doc.render(tp["index"], scale, (qx - 17.0, qy - 17.0, qx + 17.0, qy + 17.0))
            cx, cy = cross_center_px(to_array(img.samples, img.width, img.height, img.stride))
            worst = max(worst, abs((img.x0 + cx) / scale - qx), abs((img.y0 + cy) / scale - qy))
    # Rasterisation places a thin line within +-0.5 device pixel of its true
    # position (task book pit 5). The error does not grow with scale, which
    # proves there is no coordinate misalignment. sigma_p = 0.5 logical px >=
    # 0.5 device px covers it in the uncertainty model.
    tol = 0.5 / scale
    record(f"render offset @ {scale:g} px/pt", 0.0, worst, tol, unit="pt", file="ref_geometry.pdf")


@pytest.mark.parametrize("idx", [0, 5, 7, 11, 15, 47])
def test_text_lines_in_page_coordinates(reference_pdfs, idx):
    """Text positions use the same page space as everything else (rotation/UU/crop)."""
    from tests.make_reference import geometry_set

    spec = geometry_set()[idx]
    doc = MupdfBackend().open(reference_pdfs["geometry"], compute_hash=False)
    try:
        lines = doc.text_lines(idx)
    finally:
        doc.close()
    [(bbox, text)] = [(b, t) for b, t in lines if t == spec.name]
    bx, by = spec.user_to_page(*spec.mm_to_user(10.0, spec.drawing_h_mm - 12.0))  # text origin (baseline)
    assert abs(bbox[0] - bx) < 0.5
    assert bbox[1] < by <= bbox[3] + 0.5
