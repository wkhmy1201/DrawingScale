"""DocumentSession + Store: scales, calibration, regions, history, CSV, invalidation."""

from __future__ import annotations

import csv
import math
import shutil

import pytest

from drawingscale.core.calibration import ScaleStatus
from drawingscale.core.model import PageGeometry, PageKey, PagePoint, RectPt
from drawingscale.core.present import derived_scale_message, result_text
from drawingscale.core.units import PT_TO_MM
from drawingscale.core.view import ViewState
from drawingscale.pdf.mupdf_backend import MupdfBackend
from drawingscale.session import PAGE_ZONE, DocumentSession
from drawingscale.store import Store
from tests.make_reference import load_truth

ZOOM = 2.0


def sigma_at(zoom: float) -> float:
    return ViewState(100.0, 100.0, 0, zoom).pick_sigma_pt


def pt(xy, zoom=ZOOM) -> PagePoint:
    return PagePoint(xy[0], xy[1], sigma_at(zoom))


def inter(truth_page, ident, grid=0):
    for p in truth_page["grids"][grid]["intersections"]:
        if p["id"] == ident:
            return p["page"]
    raise KeyError(ident)


@pytest.fixture
def store(tmp_path):
    s = Store(tmp_path / "ds.sqlite3")
    yield s
    s.close()


@pytest.fixture
def acmv(store, reference_pdfs):
    doc = MupdfBackend().open(reference_pdfs["acmv"])
    yield DocumentSession(store, doc), load_truth(reference_pdfs["acmv"])
    doc.close()


@pytest.fixture
def reduced(store, reference_pdfs):
    doc = MupdfBackend().open(reference_pdfs["reduced"])
    yield DocumentSession(store, doc), load_truth(reference_pdfs["reduced"])
    doc.close()


def test_unset_page_shows_paper_length_only(acmv, record):
    s, truth = acmv
    a, b = pt(inter(truth["pages"][0], "A1")), pt(inter(truth["pages"][0], "A14"))
    m, r = s.measure(0, a, b)
    assert r.real is None and r.status is ScaleStatus.UNSET
    assert r.real_blocked_reason == "本页未设定比例"
    record("paper length A1-A14 (unset scale)", 113100.0 / 250.0, r.paper.value, r.paper.expanded,
           file="ref_acmv_grid.pdf", page=0)


@pytest.mark.parametrize("page", [0, 1, 2])
def test_nominal_scale_grid(acmv, record, page):
    s, truth = acmv
    tp = truth["pages"][page]
    n = tp["scale_n"]
    s.set_nominal(page, n)
    for to, bays in (("A14", 13), ("A9", 8), ("A2", 1)):
        a, b = pt(inter(tp, "A1")), pt(inter(tp, to))
        _, r = s.measure(page, a, b)
        assert r.status is ScaleStatus.NOMINAL and not r.scale_verified
        record(f"nominal 1:{n:g} A1-{to}", bays * 8700.0, r.real.value, r.real.expanded,
               file="ref_acmv_grid.pdf", page=page, rotation=tp["rotation"], zoom=f"{ZOOM * 100:g}%")


@pytest.mark.parametrize("page", [0, 1, 2])
def test_calibrate_113100_then_measure(acmv, record, page):
    """Task-book acceptance on the reference grid: calibrate 113 100, measure 69 600 / 8 700."""
    s, truth = acmv
    tp = truth["pages"][page]
    s.set_nominal(page, tp["scale_n"])
    cal = s.calibrate(page, pt(inter(tp, "A1")), pt(inter(tp, "A14")), 113100.0)
    assert cal.status is ScaleStatus.VERIFIED
    record("derived N after 113100 calibration", tp["scale_n"], cal.effective_n,
           2 * cal.u_k * cal.effective_n, unit="1:N", file="ref_acmv_grid.pdf", page=page)
    assert "推算比例" in derived_scale_message(cal) and "⚠" not in derived_scale_message(cal)
    for a_id, b_id, expect in (("A1", "A9", 69600.0), ("C3", "C4", 8700.0), ("A5", "I5", 69600.0)):
        _, r = s.measure(page, pt(inter(tp, a_id)), pt(inter(tp, b_id)))
        assert r.scale_verified
        record(f"calibrated {a_id}-{b_id}", expect, r.real.value, r.real.expanded,
               file="ref_acmv_grid.pdf", page=page, rotation=tp["rotation"])


def test_verify_nominal_scale(acmv):
    s, truth = acmv
    tp = truth["pages"][0]
    s.set_nominal(0, 250)
    new = s.verify(0, pt(inter(tp, "A1")), pt(inter(tp, "A14")), 113100.0)
    assert new.status is ScaleStatus.VERIFIED and new.nominal_n == 250
    assert s.scale(0).resolved.status is ScaleStatus.VERIFIED
    # a wrong title-block scale fails the check and stays NOMINAL
    s.set_nominal(0, 300)
    bad = s.verify(0, pt(inter(tp, "A1")), pt(inter(tp, "A14")), 113100.0)
    assert bad.status is ScaleStatus.NOMINAL and not bad.check.passed


def test_verify_requires_nominal(acmv):
    s, truth = acmv
    tp = truth["pages"][0]
    with pytest.raises(ValueError):
        s.verify(0, pt(inter(tp, "A1")), pt(inter(tp, "A14")), 113100.0)


def test_reduced_print_detected(reduced, record):
    """A1 1:100 printed at 50 %: calibrating 8 700 gives 1:200, +100 % vs title block."""
    s, truth = reduced
    tp = truth["pages"][2]
    assert tp["print_factor"] == 0.5
    s.set_nominal(2, 100)
    chk = s.verify(2, pt(inter(tp, "A1")), pt(inter(tp, "A2")), 8700.0)
    assert not chk.check.passed
    cal = s.calibrate(2, pt(inter(tp, "A1")), pt(inter(tp, "A2")), 8700.0)
    record("reduced 50% derived N", 200.0, cal.effective_n, 2 * cal.u_k * 200.0, unit="1:N",
           file="ref_reduced.pdf", page=2)
    record("reduced 50% deviation", 1.0, cal.deviation_from_nominal, 2 * cal.u_k * 2.0, unit="ratio",
           file="ref_reduced.pdf", page=2)
    msg = derived_scale_message(cal)
    assert "1:200" in msg and "+100.0%" in msg and "⚠" in msg
    _, r = s.measure(2, pt(inter(tp, "A1")), pt(inter(tp, "A6")))
    record("reduced 50% 5 bays after calibration", 5 * 8700.0, r.real.value, r.real.expanded,
           file="ref_reduced.pdf", page=2)


def test_regions_mixed_page(acmv, record):
    s, truth = acmv
    tp = truth["pages"][3]
    rects = {r["id"]: RectPt(*r["rect_page"]) for r in tp["regions"]}
    nts = s.add_region(3, rects["nts_location"], "位置图（NTS）")
    site = s.add_region(3, rects["site_1_300"], "总图 1:300")
    s.set_not_to_scale(3, nts.id)
    s.set_nominal(3, 300, site.id)

    # inside the 1:300 site plan
    a, b = pt(inter(tp, "site_A1")), pt(inter(tp, "site_A6"))
    _, r = s.measure(3, a, b)
    record("site plan 1:300 region, 5 bays", 5 * 8700.0, r.real.value, r.real.expanded,
           file="ref_acmv_grid.pdf", page=3)

    # inside the NOT TO SCALE location plan: paper only
    nl = [l for l in tp["lines"] if l["id"] == "nts_x0"][0]
    _, r = s.measure(3, pt(nl["a_page"]), pt(nl["b_page"]))
    assert r.real is None and r.status is ScaleStatus.NOT_TO_SCALE
    assert "不按比例" in r.real_blocked_reason

    # A in the site plan, B in the location plan -> refused
    _, r = s.measure(3, a, pt(nl["a_page"]))
    assert r.real is None and "不在同一比例区域" in r.real_blocked_reason

    # outside both regions -> page scale (unset); regions never inherit / leak
    _, r = s.measure(3, PagePoint(5, 5, 0.1), PagePoint(10, 5, 0.1))
    assert r.real is None and r.real_blocked_reason == "本页未设定比例"


def test_region_does_not_inherit_page_scale(acmv):
    s, truth = acmv
    s.set_nominal(0, 250)
    reg = s.add_region(0, RectPt(100, 100, 400, 400), "详图")
    _, r = s.measure(0, PagePoint(150, 150, 0.1), PagePoint(300, 150, 0.1))
    assert r.real is None and "详图" in r.real_blocked_reason
    s.set_nominal(0, 20, reg.id)
    _, r = s.measure(0, PagePoint(150, 150, 0.1), PagePoint(300, 150, 0.1))
    assert r.real.value == pytest.approx(150 * PT_TO_MM * 20, rel=1e-15)


def test_innermost_region_wins(acmv):
    s, _ = acmv
    outer = s.add_region(0, RectPt(0, 0, 1000, 1000), "outer")
    inner = s.add_region(0, RectPt(100, 100, 200, 200), "inner")
    s.set_nominal(0, 100, outer.id)
    s.set_nominal(0, 5, inner.id)
    _, r = s.measure(0, PagePoint(110, 110, 0.1), PagePoint(190, 110, 0.1))
    assert r.effective_n == pytest.approx(5)
    s.delete_region(inner.id)
    _, r = s.measure(0, PagePoint(110, 110, 0.1), PagePoint(190, 110, 0.1))
    assert r.effective_n == pytest.approx(100)


def test_old_measurements_never_drift(acmv):
    s, truth = acmv
    tp = truth["pages"][0]
    s.set_nominal(0, 250)
    m, r1 = s.measure(0, pt(inter(tp, "A1")), pt(inter(tp, "A9")))
    s.set_nominal(0, 300)  # later change of the page scale
    r2 = s.result_of(s.history(0)[0])
    assert r2 == r1  # bit-identical (dataclass equality compares float64 exactly)
    _, r3 = s.measure(0, pt(inter(tp, "A1")), pt(inter(tp, "A9")))
    assert r3.effective_n == pytest.approx(300)


def test_history_persists_bit_exact(tmp_path, reference_pdfs):
    db = tmp_path / "ds.sqlite3"
    st = Store(db)
    doc = MupdfBackend().open(reference_pdfs["acmv"])
    s = DocumentSession(st, doc)
    truth = load_truth(reference_pdfs["acmv"])["pages"][0]
    s.calibrate(0, pt(inter(truth, "A1")), pt(inter(truth, "A14")), 113100.0)
    m, r = s.measure(0, pt(inter(truth, "A1")), pt(inter(truth, "A9")), note="期望 69600")
    text1 = result_text(r, s.calibration_of(m)).as_dict()
    st.close()

    st2 = Store(db)
    s2 = DocumentSession(st2, doc)
    [m2] = s2.history(0)
    assert m2 == m
    r2 = s2.result_of(m2)
    assert r2 == r
    assert result_text(r2, s2.calibration_of(m2)).as_dict() == text1
    s2.set_note(m2.id, "改过的备注")
    assert s2.history(0)[0].note == "改过的备注"
    s2.delete_measurement(m2.id)
    assert s2.history(0) == []
    st2.close()
    doc.close()


def test_csv_export(acmv, tmp_path):
    s, truth = acmv
    tp = truth["pages"][0]
    s.calibrate(0, pt(inter(tp, "A1")), pt(inter(tp, "A14")), 113100.0)
    m1, r1 = s.measure(0, pt(inter(tp, "A1")), pt(inter(tp, "A9")), note="期望 69600")
    m2, _ = s.measure(1, pt(inter(truth["pages"][1], "A1")), pt(inter(truth["pages"][1], "A2")))
    out = s.export_csv(tmp_path / "out.csv")
    raw = out.read_bytes()
    assert raw.startswith(b"\xef\xbb\xbf")  # BOM for Excel
    rows = list(csv.DictReader(out.read_text(encoding="utf-8-sig").splitlines()))
    assert len(rows) == 2
    a = rows[0]
    assert a["页码"] == "1" and a["备注"] == "期望 69600" and a["比例状态"] == "已验证"
    assert float(a["A_x(pt)"]) == m1.a.x and float(a["B_y(pt)"]) == m1.b.y  # repr round-trip
    assert float(a["真实长度(mm,原始)"]) == r1.real.value
    assert abs(float(a["真实长度"]) - 69600.0) <= float(a["真实长度±U(mm)"])
    b = rows[1]
    assert b["真实长度"] == "" and b["不能计算真实长度的原因"] == "本页未设定比例"


def test_changed_file_invalidates_scale(tmp_path, reference_pdfs):
    pdf = tmp_path / "drawing.pdf"
    shutil.copy(reference_pdfs["acmv"], pdf)
    truth = load_truth(reference_pdfs["acmv"])["pages"][0]
    st = Store(tmp_path / "ds.sqlite3")
    be = MupdfBackend()

    doc = be.open(pdf)
    s = DocumentSession(st, doc)
    s.set_nominal(0, 250)
    doc.close()

    with open(pdf, "ab") as f:  # same path, new content (e.g. a revised issue)
        f.write(b"\n% revised\n")
    doc = be.open(pdf)
    s = DocumentSession(st, doc)
    info = s.scale(0)
    assert info.resolved.status is ScaleStatus.INVALID
    assert "文件已改变" in info.resolved.blocked_reason and info.previous.nominal_n == 250
    _, r = s.measure(0, pt(inter(truth, "A1")), pt(inter(truth, "A9")))
    assert r.real is None and r.status is ScaleStatus.INVALID
    assert s.result_of(s.history(0)[0]).status is ScaleStatus.INVALID  # stored as such

    new = s.reconfirm_previous(0)
    assert new.nominal_n == 250 and new.supersedes == info.previous.id
    assert s.scale(0).resolved.status is ScaleStatus.NOMINAL
    doc.close()
    st.close()


def test_changed_geometry_invalidates_scale(acmv):
    s, _ = acmv
    s.set_nominal(0, 250)
    key = s.page_key(0)
    g = key.geometry
    other = PageKey(key.doc_sha256, 0, PageGeometry(g.width, g.height, 90, g.boxes))
    cal = s.scale(0).resolved.calibration
    s.store.bind(other, PAGE_ZONE, cal.id)
    info = s.scale(0)
    assert info.resolved.status is ScaleStatus.INVALID
    assert "已改变" in info.resolved.blocked_reason


def test_calibration_across_regions_refused(acmv):
    s, truth = acmv
    tp = truth["pages"][3]
    for r in tp["regions"]:
        s.add_region(3, RectPt(*r["rect_page"]), r["id"])
    nl = [l for l in tp["lines"] if l["id"] == "nts_x0"][0]
    with pytest.raises(ValueError, match="不在同一比例区域"):
        s.calibrate(3, pt(nl["a_page"]), pt(inter(tp, "site_A1")), 8700.0)


def test_calibration_history_kept(acmv):
    s, _ = acmv
    c1 = s.set_nominal(0, 250)
    c2 = s.set_nominal(0, 300)
    c3 = s.set_not_to_scale(0)
    assert c2.supersedes == c1.id and c3.supersedes == c2.id
    hist = s.store.binding_history(s.sha, 0, PAGE_ZONE)
    assert [b.calibration_id for b in hist] == [c1.id, c2.id, c3.id]
    assert s.store.get_calibration(c1.id) == c1  # immutable, still there
    s.clear_scale(0)
    assert s.scale(0).resolved.status is ScaleStatus.UNSET
