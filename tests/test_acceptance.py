"""The real-drawing acceptance tool, checked on the reference PDFs (incl. negative cases)."""

from __future__ import annotations

import dataclasses

import pytest

from drawingscale.acceptance import alignment_check, evaluate_csv, main, parse_pages, summarize_page
from drawingscale.core.model import PagePoint, RectPt
from drawingscale.core.view import ViewState
from drawingscale.pdf.mupdf_backend import MupdfBackend
from drawingscale.session import DocumentSession
from drawingscale.store import Store
from tests.make_reference import load_truth

S = ViewState(100, 100, 0, 2.0).pick_sigma_pt


class Proxy:
    """Wraps a document and deliberately breaks one thing."""

    def __init__(self, doc, shift_px=0, rotation=None):
        self._d, self.shift, self.rotation = doc, shift_px, rotation

    def __getattr__(self, name):
        return getattr(self._d, name)

    def page_info(self, i):
        info = self._d.page_info(i)
        return info if self.rotation is None else dataclasses.replace(info, rotation=self.rotation)

    def render(self, i, scale, clip):
        img = self._d.render(i, scale, clip)
        return dataclasses.replace(img, x0=img.x0 + self.shift, y0=img.y0 + self.shift)


@pytest.fixture
def acmv_doc(reference_pdfs):
    d = MupdfBackend().open(reference_pdfs["acmv"])
    yield d
    d.close()


def test_page_summary_finds_scale_texts(acmv_doc):
    s0 = summarize_page(acmv_doc, 0)
    assert s0.iso == "A1" and s0.rotation == 0 and any("1:250" in t for t in s0.scale_texts)
    s2 = summarize_page(acmv_doc, 2)
    assert s2.rotation == 90 and s2.width_mm < s2.height_mm  # displayed orientation
    s3 = summarize_page(acmv_doc, 3)
    assert any("NOT TO SCALE" in t for t in s3.scale_texts) and any("1:300" in t for t in s3.scale_texts)


@pytest.mark.parametrize("page", [0, 1, 2, 3])
def test_alignment_passes_on_reference(acmv_doc, record, page):
    a = alignment_check(acmv_doc, page)
    assert a.verdict == "通过" and a.n_used >= 10 and a.n_blank == 0
    record("acceptance tool: render vs vector, p95", 0.0, a.p95_px, 0.5, unit="render px",
           file="ref_acmv_grid.pdf", page=page, samples=a.n_used)


@pytest.mark.parametrize("idx", [0, 7, 11, 15, 47, 49])
def test_alignment_passes_rotation_userunit_crop(reference_pdfs, idx):
    d = MupdfBackend().open(reference_pdfs["geometry"], compute_hash=False)
    try:
        a = alignment_check(d, idx, min_len_mm=5.0)
    finally:
        d.close()
    assert a.verdict == "通过", (a.n_used, a.errors_px)


def test_alignment_detects_shifted_display(acmv_doc):
    a = alignment_check(Proxy(acmv_doc, shift_px=2), 0)
    assert a.verdict == "不通过" and a.p95_px > 1.5


def test_alignment_detects_wrong_rotation(acmv_doc):
    a = alignment_check(Proxy(acmv_doc, rotation=90), 0)
    assert a.verdict != "通过"


def test_parse_pages():
    assert parse_pages("1,3,10-12", 30) == [0, 2, 9, 10, 11]
    assert parse_pages(None, 3) == [0, 1, 2]
    assert parse_pages("0,31", 30) == []


def _make_csv(tmp_path, reference_pdfs, wrong=False):
    st = Store(tmp_path / "ds.sqlite3")
    doc = MupdfBackend().open(reference_pdfs["acmv"])
    s = DocumentSession(st, doc)
    tp = load_truth(reference_pdfs["acmv"])["pages"]

    def g(page, ident):
        for p in tp[page]["grids"][0]["intersections"]:
            if p["id"] == ident:
                return PagePoint(*p["page"], S)

    s.calibrate(0, g(0, "A1"), g(0, "A14"), 113100.0)
    s.measure(0, g(0, "A1"), g(0, "A9"), note="期望 69600")
    s.measure(0, g(0, "C3"), g(0, "C4"), note="期望 8,700 一跨")
    s.measure(0, g(0, "A1"), g(0, "I1"), note="期望 70000" if wrong else "期望 69600 竖向")
    s.measure(0, g(0, "A1"), g(0, "A2"))  # no expectation -> not evaluated
    regs = [s.add_region(3, RectPt(*r["rect_page"]), r["id"]) for r in tp[3]["regions"]]
    s.set_not_to_scale(3, regs[0].id)
    s.set_nominal(3, 300, regs[1].id)
    nl = [l for l in tp[3]["lines"] if l["id"] == "nts_x0"][0]
    s.measure(3, PagePoint(*nl["a_page"], S), PagePoint(*nl["b_page"], S), note="期望 拒绝（NTS）")
    s.measure(3, PagePoint(*nl["a_page"], S), g(3, "site_A1"), note="期望 拒绝（跨区域）")
    out = s.export_csv(tmp_path / "m.csv")
    doc.close()
    st.close()
    return out


def test_evaluate_csv(tmp_path, reference_pdfs):
    checks, n = evaluate_csv(_make_csv(tmp_path, reference_pdfs))
    assert n == 6 and len(checks) == 5
    assert all(c.passed for c in checks), [(c.note, c.real, c.u, c.paper_ok) for c in checks]
    assert [c.expected for c in checks] == [69600.0, 8700.0, 69600.0, None, None]
    for c in checks[:3]:
        assert c.within_u and c.paper_error_mm < 0.01


def test_evaluate_csv_catches_wrong_value(tmp_path, reference_pdfs):
    checks, _ = evaluate_csv(_make_csv(tmp_path, reference_pdfs, wrong=True))
    bad = [c for c in checks if not c.passed]
    assert len(bad) == 1 and bad[0].expected == 70000.0
    # 400 mm real at 1:250 = 1.6 mm on paper
    assert bad[0].paper_error_mm == pytest.approx(1.6, abs=0.01)


def test_paper_error_rule():
    from drawingscale.acceptance import CsvCheck
    from drawingscale.core.calibration import nominal_k

    k = nominal_k(300)
    ok = CsvCheck(1, "10", "期望 69600", 69600.0, 69600.0 + 0.29 * 300, 30.0, k, True, "")
    assert ok.passed and not ok.within_u  # outside ±U (human aim) but within 0.3 mm on paper
    bad = CsvCheck(2, "10", "期望 69600", 69600.0, 69600.0 + 0.31 * 300, 30.0, k, True, "")
    assert not bad.passed
    coarse = CsvCheck(3, "10", "期望 69600", 69600.0, 69600.0, 120.0, k, False, "")
    assert not coarse.passed  # zoom too low for 0.3 mm


def test_main_writes_report(tmp_path, reference_pdfs):
    csv_path = _make_csv(tmp_path, reference_pdfs)
    out = tmp_path / "report.md"
    rc = main([str(reference_pdfs["acmv"]), "--csv", str(csv_path), "--out", str(out)])
    text = out.read_text(encoding="utf-8")
    assert rc == 0
    for heading in ("## 1. 每页基本信息", "## 2. 显示对齐", "## 3. 人工测量核对", "## 结论"):
        assert heading in text
    assert "**不通过**" not in text
    wrong_dir = tmp_path / "w"
    wrong_dir.mkdir()
    wrong_csv = _make_csv(wrong_dir, reference_pdfs, wrong=True)
    rc = main([str(reference_pdfs["acmv"]), "--csv", str(wrong_csv), "--out", str(out), "--pages", "1"])
    assert rc == 1 and "**不通过**" in out.read_text(encoding="utf-8")
