"""End-to-end tests of the main window: what you SEE is what you MEASURE.

Points are located in the actual screen pixels (blue reference crosses or
crossings of grid lines) and clicked with real mouse events at those
sub-pixel positions. Between the two clicks the view is zoomed/panned, the
way a user brings a distant point B into view.
"""

from __future__ import annotations

import csv
import math

import pytest
from PySide6.QtCore import QPointF, Qt
from PySide6.QtTest import QTest

from drawingscale.app.main import MainWindow
from drawingscale.core.calibration import ScaleStatus
from drawingscale.core.measure import display_components
from drawingscale.core.units import PT_TO_MM
from drawingscale.store import Store
from tests.gui.helpers import click, drag, seen, wait_exact
from tests.make_reference import load_truth

pytestmark = pytest.mark.gui


@pytest.fixture
def win(qtbot, tmp_path):
    w = MainWindow(Store(tmp_path / "ds.sqlite3"))
    qtbot.addWidget(w)
    w.resize(1200, 850)
    w.show()
    qtbot.waitExposed(w)
    w.answers = {}
    w.messages = []
    w.ask_known_length = lambda title, paper: w.answers.get("known")
    w.ask_region_label = lambda: w.answers.get("label", "区域")
    w.ask_save_path = lambda s: str(tmp_path / s)
    w.notify = lambda t, m: w.messages.append((t, m))
    yield w
    w.close()


def open_ref(win, qtbot, path, page=0):
    win.open_file(path, page)
    wait_exact(qtbot, win.view)
    return load_truth(path)


def inter(tp, ident, grid=0):
    for p in tp["grids"][grid]["intersections"]:
        if p["id"] == ident:
            return p["page"]
    raise KeyError(ident)


def two_clicks(win, qtbot, a_xy, b_xy, zoom, kind):
    """Click A (seen on screen), pan/zoom to B, click B (seen on screen)."""
    v = win.view
    pa = seen(qtbot, v, a_xy, zoom, kind)
    click(v, pa)
    pb = seen(qtbot, v, b_xy, zoom, kind)
    click(v, pb)


def last_result(win):
    m, _ = win.last
    return m, win.session.result_of(m)


# ---------------------------------------------------------------------------------- E2E
@pytest.mark.parametrize("idx", [0, 7, 24, 47, 49])
@pytest.mark.parametrize("zoom", [1.0, 2.0, 4.0])
def test_e2e_measure_marks(win, qtbot, reference_pdfs, record, idx, zoom):
    """M1 -> M2 on pages with every rotation / UserUnit / CropBox case."""
    truth = open_ref(win, qtbot, reference_pdfs["geometry"], idx)
    tp = truth["pages"][idx]
    m1, m2 = tp["marks"][0]["page"], tp["marks"][1]["page"]
    win.set_tool(win.measure_tool)
    n_before = len(win.session.history())
    two_clicks(win, qtbot, m1, m2, zoom, "mark")
    assert len(win.session.history()) == n_before + 1
    m, r = last_result(win)
    true_pt = math.hypot(m2[0] - m1[0], m2[1] - m1[1])
    cond = dict(file="ref_geometry.pdf", page=idx, rotation=tp["rotation"], uu=tp["user_unit"],
                crop=tp["crop_offset"], zoom=f"{zoom * 100:g}%", dpr=win.view.dpr())
    record("E2E paper length M1-M2", true_pt * PT_TO_MM, r.paper.value, r.paper.expanded, **cond)
    tdx, tdy = display_components(m.a.__class__(*m1), m.a.__class__(*m2), tp["rotation"])
    record("E2E paper ΔX M1-M2", tdx * PT_TO_MM, r.paper_dx.value, r.paper_dx.expanded, **cond)
    record("E2E paper ΔY M1-M2", tdy * PT_TO_MM, r.paper_dy.value, r.paper_dy.expanded, **cond)
    assert r.real is None and r.real_blocked_reason == "本页未设定比例"


@pytest.mark.parametrize("page", [0, 2])
def test_e2e_calibrate_113100_measure_69600_8700(win, qtbot, reference_pdfs, record, page):
    """Task-book acceptance flow on an ACMV-like grid (1:250 and rotated 1:300 + CropBox)."""
    truth = open_ref(win, qtbot, reference_pdfs["acmv"], page)
    tp = truth["pages"][page]
    n = tp["scale_n"]
    zoom = 2.0
    # 1) title-block scale via the panel
    win.scale_panel.scale_combo.setCurrentText(f"1:{n:g}")
    win.scale_panel.apply_btn.click()
    assert win.session.scale(page).resolved.status is ScaleStatus.NOMINAL
    # 2) known-distance calibration: grid 1 -> 14 = 113 100 mm
    win.answers["known"] = (113100.0, 0.0)
    win.set_tool(win.cal_tool)
    two_clicks(win, qtbot, inter(tp, "A1"), inter(tp, "A14"), zoom, "grid")
    cal = win.session.scale(page).resolved.calibration
    assert cal.status is ScaleStatus.VERIFIED
    msg = win.scale_panel.message_label.text()
    assert msg.startswith("推算比例 1:") and f"与图签标注 1:{n:g} 相差" in msg and "⚠" not in msg
    record("E2E derived N (113100 calibration)", n, cal.effective_n, 2 * cal.u_k * cal.effective_n,
           unit="1:N", file="ref_acmv_grid.pdf", page=page, zoom="200%", dpr=win.view.dpr())
    # 3) measure 69 600 and 8 700 — after calibration the tool switches to measuring
    assert win.view.tool is win.measure_tool
    for a, b, expect in (("A1", "A9", 69600.0), ("C3", "C4", 8700.0), ("B5", "I5", 60900.0)):
        two_clicks(win, qtbot, inter(tp, a), inter(tp, b), zoom, "grid")
        _, r = last_result(win)
        assert r.scale_verified
        record(f"E2E calibrated {a}-{b}", expect, r.real.value, r.real.expanded,
               file="ref_acmv_grid.pdf", page=page, rotation=tp["rotation"], zoom="200%", dpr=win.view.dpr())
        assert r.within_tolerance, f"paper uncertainty {r.paper_equiv_expanded_mm} > 0.3 mm"
    # the result panel shows the last one with ± and the verified status
    t = win.result_panel.texts()
    assert "±" in t["real"] and t["status"] == "已验证"


def test_e2e_reduced_print_detected(win, qtbot, reference_pdfs, record):
    truth = open_ref(win, qtbot, reference_pdfs["reduced"], 2)
    tp = truth["pages"][2]
    win.scale_panel.scale_combo.setCurrentText("1:100")
    win.scale_panel.apply_btn.click()
    win.answers["known"] = (8700.0, 0.0)
    win.set_tool(win.cal_tool)
    two_clicks(win, qtbot, inter(tp, "A1"), inter(tp, "A2"), 3.0, "grid")
    cal = win.session.scale(2).resolved.calibration
    msg = win.scale_panel.message_label.text()
    assert "推算比例 1:200" in msg or "推算比例 1:199" in msg or "推算比例 1:201" in msg
    assert "+100" in msg and "⚠" in msg
    record("E2E reduced print derived N", 200.0, cal.effective_n, 2 * cal.u_k * cal.effective_n,
           unit="1:N", file="ref_reduced.pdf", page=2, zoom="300%")


def test_e2e_regions_on_mixed_page(win, qtbot, reference_pdfs, record):
    truth = open_ref(win, qtbot, reference_pdfs["acmv"], 3)
    tp = truth["pages"][3]
    v = win.view
    v.fit()
    wait_exact(qtbot, v)
    # draw both regions with the region tool (drag from corner to corner)
    for reg, label in ((tp["regions"][0], "位置图 NTS"), (tp["regions"][1], "总图 1:300")):
        win.answers["label"] = label
        win.set_tool(win.region_tool)
        x0, y0, x1, y1 = reg["rect_page"]
        drag(v, v.page_to_view(x0, y0), v.page_to_view(x1, y1))
    regs = win.session.regions(3)
    assert [r.label for r in regs] == ["位置图 NTS", "总图 1:300"]
    # set the scales per zone through the panel
    win._select_zone(regs[0].id)
    win.scale_panel.nts_btn.click()
    win._select_zone(regs[1].id)
    win.scale_panel.scale_combo.setCurrentText("1:300")
    win.scale_panel.apply_btn.click()
    assert "⚠ 本页未设定比例" in win.warn_label.text()

    win.set_tool(win.measure_tool)
    two_clicks(win, qtbot, inter(tp, "site_A1"), inter(tp, "site_A6"), 2.0, "grid")
    _, r = last_result(win)
    record("E2E site plan region 1:300, 5 bays", 5 * 8700.0, r.real.value, r.real.expanded,
           file="ref_acmv_grid.pdf", page=3, zoom="200%")
    # A in the site plan, B in the NTS location plan -> refused, paper length still shown
    nl = [l for l in tp["lines"] if l["id"] == "nts_x0"][0]
    click(v, v.page_to_view(*inter(tp, "site_A1")))
    v.fit()
    wait_exact(qtbot, v)
    click(v, v.page_to_view(*nl["a_page"]))
    t = win.result_panel.texts()
    assert t["real"] == "—" and "不在同一比例区域" in t["note"] and "mm" in t["paper"]
    # inside the NTS area
    click(v, v.page_to_view(*nl["a_page"]))
    click(v, v.page_to_view(*nl["b_page"]))
    t = win.result_panel.texts()
    assert t["real"] == "—" and "不按比例" in t["note"]


@pytest.mark.parametrize("idx", [0, 5])  # rotation 0 and 90
def test_shift_locks_on_screen_axis(win, qtbot, reference_pdfs, idx):
    open_ref(win, qtbot, reference_pdfs["geometry"], idx)
    v = win.view
    win.set_tool(win.measure_tool)
    p1 = QPointF(300.3, 400.7)
    drag(v, p1, QPointF(700.9, 431.2), Qt.ShiftModifier)
    m, r = last_result(win)
    assert r.paper_dy.value == 0.0 and r.paper_dx.value > 0
    drag(v, p1, QPointF(322.1, 760.4), Qt.ShiftModifier)
    m, r = last_result(win)
    assert r.paper_dx.value == 0.0 and r.paper_dy.value > 0


def test_click_click_and_esc_cancel(win, qtbot, reference_pdfs):
    open_ref(win, qtbot, reference_pdfs["geometry"], 0)
    v = win.view
    win.set_tool(win.measure_tool)
    click(v, QPointF(200, 200))
    assert win.measure_tool.active
    QTest.keyClick(v, Qt.Key_Escape)
    assert not win.measure_tool.active
    assert win.session.history() == []
    click(v, QPointF(200, 200))
    click(v, QPointF(400, 300))
    assert len(win.session.history()) == 1
    m, _ = last_result(win)
    assert (m.a.x, m.a.y) == v.state.to_page(200, 200)
    assert (m.b.x, m.b.y) == v.state.to_page(400, 300)


def test_pick_refused_while_rendering(win, qtbot, reference_pdfs):
    open_ref(win, qtbot, reference_pdfs["geometry"], 0)
    v = win.view
    win.set_tool(win.measure_tool)
    v._exact = False
    click(v, QPointF(200, 200))
    assert not win.measure_tool.active


def test_status_bar_paper_tolerance(win, qtbot, reference_pdfs):
    open_ref(win, qtbot, reference_pdfs["acmv"], 0)
    win.view.zoom_to(1.0)
    assert "✘" in win.sb_pick.text()
    win.view.zoom_to(2.0)
    assert "✔" in win.sb_pick.text()
    assert "（A1）" in win.sb_size.text()


# ---------------------------------------------------------------------------------- invariance
def test_values_invariant_under_view_changes(win, qtbot, reference_pdfs, tmp_path):
    """Stored values and all displayed text are bit-identical after zoom / pan / resize /
    maximize / restore / page switch (task-book hard rule)."""
    truth = open_ref(win, qtbot, reference_pdfs["acmv"], 0)
    tp = truth["pages"][0]
    win.scale_panel.scale_combo.setCurrentText("1:250")
    win.scale_panel.apply_btn.click()
    win.set_tool(win.measure_tool)
    two_clicks(win, qtbot, inter(tp, "A1"), inter(tp, "A9"), 2.0, "grid")
    m0, r0 = last_result(win)
    stored0 = win.session.history()[0].to_dict()
    panel0 = win.result_panel.texts()
    hist0 = win.history_panel.cell_texts()
    csv0 = win.export_csv().read_bytes()
    v = win.view

    def check(step):
        assert win.session.history()[0].to_dict() == stored0, step
        assert win.session.result_of(win.session.history()[0]) == r0, step
        assert win.result_panel.texts() == panel0, step
        assert win.history_panel.cell_texts() == hist0, step
        assert win.export_csv().read_bytes() == csv0, step

    for z in (0.1, 0.25, 0.5, 1.0, 1.5, 2.0, 4.0, 8.0, 16.0, 64.0):
        v.zoom_to(z)
        v.pan_by(37.3, -11.9)
        qtbot.wait(5)
        check(f"zoom {z}")
    for size in ((800, 600), (1600, 1000), (1013, 777)):
        win.resize(*size)
        qtbot.wait(10)
        check(f"resize {size}")
    win.showMaximized()
    qtbot.wait(20)
    check("maximized")
    win.showNormal()
    qtbot.wait(20)
    check("restored")
    win.set_page(1)
    win.set_page(0)
    check("page switch")
    # a NEW measurement of the same points at another zoom agrees within ±U
    two_clicks(win, qtbot, inter(tp, "A1"), inter(tp, "A9"), 6.0, "grid")
    _, r1 = last_result(win)
    assert abs(r1.real.value - r0.real.value) <= math.hypot(r0.real.expanded, r1.real.expanded)


# ---------------------------------------------------------------------------------- history / CSV
def test_history_delete_and_export(win, qtbot, reference_pdfs, tmp_path):
    open_ref(win, qtbot, reference_pdfs["geometry"], 0)
    v = win.view
    win.set_tool(win.measure_tool)
    drag(v, QPointF(100, 100), QPointF(300, 100))
    drag(v, QPointF(100, 200), QPointF(100, 400))
    hp = win.history_panel
    assert hp.table.rowCount() == 2
    hp.table.item(1, 7).setText("期望 xx")  # edit note
    assert win.session.history()[1].note == "期望 xx"
    hp.table.selectRow(0)
    hp.delete_btn.click()
    assert hp.table.rowCount() == 1 and len(win.session.history()) == 1
    out = win.export_csv()
    rows = list(csv.reader(out.read_text(encoding="utf-8-sig").splitlines()))
    assert rows[0][0] == "序号" and len(rows) == 2 and rows[1][3] == "期望 xx"


def test_nts_page_blocks_real_length(win, qtbot, reference_pdfs):
    open_ref(win, qtbot, reference_pdfs["geometry"], 0)
    win.scale_panel.nts_btn.click()
    win.set_tool(win.measure_tool)
    drag(win.view, QPointF(100, 100), QPointF(300, 100))
    t = win.result_panel.texts()
    assert t["real"] == "—" and "不按比例" in t["note"] and "mm" in t["paper"]
    assert t["status"] == "不按比例"
