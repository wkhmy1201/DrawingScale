"""Main window: PDF view + scale / result / history panels + status bar."""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Callable

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QAction, QActionGroup, QColor, QFont, QKeySequence, QPainter, QPen
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QDockWidget,
    QDoubleSpinBox,
    QFileDialog,
    QFormLayout,
    QInputDialog,
    QLabel,
    QMainWindow,
    QMessageBox,
    QScrollArea,
    QSpinBox,
    QToolBar,
    QVBoxLayout,
    QWidget,
)

from drawingscale import __version__
from drawingscale.app.panels import STATUS_COLORS, HistoryPanel, ResultPanel, ScalePanel, parse_scale
from drawingscale.app.tools import TwoPointTool, draw_endpoint, rect_from_points
from drawingscale.app.viewer import PageView, zoom_levels
from drawingscale.core.calibration import Method, ScaleStatus
from drawingscale.core.measure import DEFAULT_PAPER_TOLERANCE_MM
from drawingscale.core.model import Measurement, PagePoint
from drawingscale.core.present import (
    calibration_text,
    derived_scale_message,
    paper_size_text,
    quantity_text,
    result_text,
    scale_n_text,
    tolerance_text,
)
from drawingscale.core.units import PT_TO_MM
from drawingscale.pdf.backend import PdfBackend
from drawingscale.pdf.mupdf_backend import MupdfBackend
from drawingscale.session import PAGE_ZONE, DocumentSession
from drawingscale.store import Store

C_MEASURE = QColor(0, 140, 60)
C_CAL = QColor(230, 110, 0)
C_VERIFY = QColor(150, 60, 200)
C_REGION = QColor(20, 90, 220)


class KnownLengthDialog(QDialog):
    def __init__(self, title: str, paper_mm: float, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle(title)
        lay = QVBoxLayout(self)
        lay.addWidget(QLabel(f"两点在图纸上相距 {paper_mm:.3f} mm。请输入它代表的真实距离："))
        form = QFormLayout()
        self.length = QDoubleSpinBox()
        self.length.setRange(0.001, 1e9)
        self.length.setDecimals(3)
        self.length.setValue(8700.0)
        self.length.setSuffix(" mm")
        self.sigma = QDoubleSpinBox()
        self.sigma.setRange(0.0, 1e6)
        self.sigma.setDecimals(3)
        self.sigma.setSuffix(" mm")
        self.sigma.setToolTip("已知距离本身的不确定度（1σ）。图上标注尺寸通常填 0。")
        form.addRow("真实距离", self.length)
        form.addRow("该距离的不确定度（可填 0）", self.sigma)
        lay.addLayout(form)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        lay.addWidget(bb)


class MainWindow(QMainWindow):
    def __init__(self, store: Store | None = None, backend: PdfBackend | None = None) -> None:
        super().__init__()
        self.setWindowTitle(f"DrawingScale {__version__}")
        self.resize(1400, 900)
        self.store = store or Store()
        self.backend = backend or MupdfBackend()
        self.doc = None
        self.session: DocumentSession | None = None
        self.user_max: int | None = None
        self.tolerance_mm = DEFAULT_PAPER_TOLERANCE_MM
        self.last: tuple[Measurement, object] | None = None
        self._current_zone = PAGE_ZONE

        # injectable dialogs (tests replace these)
        self.ask_known_length: Callable[[str, float], tuple[float, float] | None] = self._dialog_known_length
        self.ask_region_label: Callable[[], str | None] = self._dialog_region_label
        self.ask_save_path: Callable[[str], str | None] = self._dialog_save_path
        self.notify: Callable[[str, str], None] = self._dialog_notify

        self.view = PageView()
        self.setCentralWidget(self.view)
        self.view.overlays.append(self._paint_overlays)

        # tools
        self.measure_tool = TwoPointTool("measure", C_MEASURE, self._measure_done, self._preview)
        self.cal_tool = TwoPointTool("calibrate", C_CAL, self._calibrate_done, self._preview)
        self.verify_tool = TwoPointTool("verify", C_VERIFY, self._verify_done, self._preview)
        self.region_tool = TwoPointTool("region", C_REGION, self._region_done, None, shape="rect")

        self._build_panels()
        self._build_toolbar()
        self._build_statusbar()
        self._wire()
        self._refresh_all()

    # ================================================================== UI construction
    def _build_panels(self) -> None:
        side = QWidget()
        lay = QVBoxLayout(side)
        self.scale_panel = ScalePanel()
        self.result_panel = ResultPanel()
        lay.addWidget(self.scale_panel)
        lay.addWidget(self.result_panel)
        lay.addStretch(1)
        scroll = QScrollArea()
        scroll.setWidget(side)
        scroll.setWidgetResizable(True)
        scroll.setMinimumWidth(340)
        dock = QDockWidget("比例与结果")
        dock.setObjectName("side")
        dock.setWidget(scroll)
        dock.setFeatures(QDockWidget.DockWidgetMovable | QDockWidget.DockWidgetFloatable)
        self.addDockWidget(Qt.RightDockWidgetArea, dock)

        self.history_panel = HistoryPanel()
        hd = QDockWidget("测量记录")
        hd.setObjectName("history")
        hd.setWidget(self.history_panel)
        hd.setFeatures(QDockWidget.DockWidgetMovable | QDockWidget.DockWidgetFloatable)
        self.addDockWidget(Qt.BottomDockWidgetArea, hd)

    def _build_toolbar(self) -> None:
        tb = QToolBar("main")
        tb.setObjectName("main")
        self.addToolBar(tb)
        self.act_open = QAction("打开…", self)
        self.act_open.setShortcut(QKeySequence.Open)
        tb.addAction(self.act_open)
        tb.addSeparator()
        self.act_prev = QAction("◀ 上一页", self)
        self.act_next = QAction("下一页 ▶", self)
        tb.addAction(self.act_prev)
        self.page_spin = QSpinBox()
        self.page_spin.setMinimum(1)
        self.page_spin.setMaximum(1)
        self.page_spin.setKeyboardTracking(False)
        tb.addWidget(self.page_spin)
        self.page_count_label = QLabel(" / 0 ")
        tb.addWidget(self.page_count_label)
        tb.addAction(self.act_next)
        tb.addSeparator()
        self.zoom_combo = QComboBox()
        self.zoom_combo.setEditable(True)
        self.zoom_combo.setMinimumContentsLength(7)
        for z in zoom_levels():
            self.zoom_combo.addItem(f"{z * 100:g}%", z)
        tb.addWidget(self.zoom_combo)
        self.act_fit = QAction("适合页面", self)
        self.act_fit.setShortcut(QKeySequence("Ctrl+0"))
        tb.addAction(self.act_fit)
        tb.addSeparator()

        self.tool_group = QActionGroup(self)
        self.tool_group.setExclusive(True)

        def tool_action(text, key, tool):
            a = QAction(text, self)
            a.setCheckable(True)
            a.setShortcut(QKeySequence(key))
            a.setData(tool)
            self.tool_group.addAction(a)
            tb.addAction(a)
            return a

        self.act_pan = tool_action("✋ 浏览", "H", None)
        self.act_measure = tool_action("📏 测量", "M", self.measure_tool)
        self.act_cal = tool_action("校准", "C", self.cal_tool)
        self.act_verify = tool_action("核对", "V", self.verify_tool)
        self.act_region = tool_action("区域", "R", self.region_tool)
        self.act_pan.setChecked(True)

        menu = self.menuBar().addMenu("文件")
        menu.addAction(self.act_open)
        self.act_export = QAction("导出测量记录 CSV…", self)
        menu.addAction(self.act_export)
        vm = self.menuBar().addMenu("显示")
        dm = vm.addMenu("显示位数上限")
        self.decimals_group = QActionGroup(self)
        for label, val in (("自动（按误差）", None), ("最多 0 位小数", 0), ("最多 1 位小数", 1),
                           ("最多 2 位小数", 2), ("最多 3 位小数", 3)):
            a = QAction(label, self)
            a.setCheckable(True)
            a.setData(val)
            a.setChecked(val is None)
            self.decimals_group.addAction(a)
            dm.addAction(a)

    def _build_statusbar(self) -> None:
        sb = self.statusBar()
        self.sb_page = QLabel()
        self.sb_zoom = QLabel()
        self.sb_scale = QLabel()
        self.sb_mouse = QLabel()
        self.sb_pick = QLabel()
        self.sb_size = QLabel()
        self.sb_render = QLabel()
        for w in (self.sb_page, self.sb_zoom, self.sb_scale, self.sb_mouse, self.sb_pick, self.sb_size, self.sb_render):
            sb.addPermanentWidget(w)
        self.warn_label = QLabel()
        f = QFont()
        f.setBold(True)
        self.warn_label.setFont(f)
        sb.addWidget(self.warn_label, 1)

    def _wire(self) -> None:
        self.act_open.triggered.connect(self._open_dialog)
        self.act_prev.triggered.connect(lambda: self.set_page(self.view.page_index - 1))
        self.act_next.triggered.connect(lambda: self.set_page(self.view.page_index + 1))
        self.page_spin.valueChanged.connect(lambda v: self.set_page(v - 1))
        self.zoom_combo.activated.connect(self._zoom_combo_activated)
        self.zoom_combo.lineEdit().returnPressed.connect(self._zoom_combo_entered)
        self.act_fit.triggered.connect(self.view.fit)
        self.tool_group.triggered.connect(lambda a: self.set_tool(a.data()))
        self.decimals_group.triggered.connect(self._decimals_changed)
        self.act_export.triggered.connect(self.export_csv)

        self.view.viewChanged.connect(self._view_changed)
        self.view.pageChanged.connect(lambda _i: self._refresh_all())
        self.view.mousePage.connect(self._mouse_page)
        self.view.renderStateChanged.connect(self._render_state)
        self.view.pickRefused.connect(lambda msg: self.statusBar().showMessage(msg, 3000))

        sp = self.scale_panel
        sp.zone_combo.currentIndexChanged.connect(self._zone_changed)
        sp.apply_btn.clicked.connect(self._apply_scale)
        sp.scale_combo.lineEdit().returnPressed.connect(self._apply_scale)
        sp.nts_btn.clicked.connect(self._apply_nts)
        sp.clear_btn.clicked.connect(self._clear_scale)
        sp.calibrate_btn.clicked.connect(lambda: self.act_cal.trigger())
        sp.verify_btn.clicked.connect(lambda: self.act_verify.trigger())
        sp.region_btn.clicked.connect(lambda: self.act_region.trigger())
        sp.delete_region_btn.clicked.connect(self._delete_region)
        sp.reconfirm_btn.clicked.connect(self._reconfirm)

        hp = self.history_panel
        hp.deleteRequested.connect(self._delete_measurements)
        hp.exportRequested.connect(self.export_csv)
        hp.noteEdited.connect(self._note_edited)
        hp.rowActivated.connect(self._goto_measurement)
        hp.page_only.toggled.connect(lambda _v: self._refresh_history())

    # ================================================================== dialogs (injectable)
    def _dialog_known_length(self, title: str, paper_mm: float):
        d = KnownLengthDialog(title, paper_mm, self)
        if d.exec() != QDialog.Accepted:
            return None
        return d.length.value(), d.sigma.value()

    def _dialog_region_label(self) -> str | None:
        text, ok = QInputDialog.getText(self, "比例区域", "区域名称（如：总图 1:300、位置图 NTS）：")
        return text if ok else None

    def _dialog_save_path(self, suggested: str) -> str | None:
        path, _ = QFileDialog.getSaveFileName(self, "导出测量记录", suggested, "CSV (*.csv)")
        return path or None

    def _dialog_notify(self, title: str, text: str) -> None:
        QMessageBox.information(self, title, text)

    # ================================================================== document
    def _open_dialog(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "打开 PDF 图纸", "", "PDF (*.pdf)")
        if path:
            self.open_file(path)

    def open_file(self, path: str | Path, page: int = 0) -> None:
        self.close_file()
        doc = self.backend.open(path)
        self.doc = doc
        self.session = DocumentSession(self.store, doc, self.tolerance_mm)
        self.setWindowTitle(f"DrawingScale {__version__} — {Path(path).name}")
        self.page_spin.blockSignals(True)
        self.page_spin.setMaximum(doc.page_count)
        self.page_spin.blockSignals(False)
        self.page_count_label.setText(f" / {doc.page_count} ")
        self.view.set_document(self.backend, doc, page)
        self._refresh_all()

    def close_file(self) -> None:
        self.view.close_document()
        if self.doc is not None:
            self.doc.close()
        self.doc = None
        self.session = None
        self.last = None

    def closeEvent(self, ev) -> None:  # noqa: N802
        self.close_file()
        super().closeEvent(ev)

    def set_page(self, index: int) -> None:
        if self.doc is None:
            return
        index = max(0, min(self.doc.page_count - 1, index))
        if index != self.view.page_index:
            self.view.set_page(index)

    @property
    def page(self) -> int:
        return self.view.page_index

    # ================================================================== tools
    def set_tool(self, tool) -> None:
        self.view.set_tool(tool)
        for a in self.tool_group.actions():
            if a.data() is tool and not a.isChecked():
                a.setChecked(True)
        hints = {
            None: "浏览：拖动平移，滚轮/触控板缩放",
            self.measure_tool: "测量：点 A 再点 B，或按住拖动；按住 Shift 锁定水平/垂直；Esc 取消",
            self.cal_tool: "校准：点已知距离的两端（如轴线 1→14），然后输入真实距离",
            self.verify_tool: "核对：点已知距离的两端，检查图签比例是否正确",
            self.region_tool: "区域：拖出一个矩形，框住使用另一比例的图",
        }
        self.statusBar().showMessage(hints.get(tool, ""), 6000)
        self.view.setFocus()

    def _preview(self, a: PagePoint | None, b: PagePoint | None) -> None:
        if self.session is None:
            return
        if a is None:
            self._show_last()
            return
        if b is None:
            self.result_panel.show_result("已选 A 点，请点 B 点", None)
            return
        r = self.session.preview(self.page, a, b)
        rs, _ = self.session.resolve(self.page, a, b)
        self.result_panel.show_result("（预览，未保存）", result_text(r, rs.calibration, self.user_max))

    def _measure_done(self, a: PagePoint, b: PagePoint) -> None:
        if self.session is None:
            return
        m, r = self.session.measure(self.page, a, b)
        self.last = (m, r)
        self._show_last()
        self._refresh_history()
        self.view.update()

    def _ask_reference(self, title: str, a: PagePoint, b: PagePoint):
        paper = math.hypot(b.x - a.x, b.y - a.y) * PT_TO_MM
        return self.ask_known_length(title, paper)

    def _calibrate_done(self, a: PagePoint, b: PagePoint) -> None:
        if self.session is None:
            return
        ok, zone_id, reason = self.session.zone_for_points(self.page, a, b)
        if not ok:
            self.notify("不能校准", reason)
            return
        ans = self._ask_reference("已知距离校准", a, b)
        if ans is None:
            return
        cal = self.session.calibrate(self.page, a, b, ans[0], ans[1])
        self._select_zone(zone_id)
        self._refresh_all()
        self.scale_panel.message_label.setText(derived_scale_message(cal))
        self.set_tool(self.measure_tool)

    def _verify_done(self, a: PagePoint, b: PagePoint) -> None:
        if self.session is None:
            return
        ok, zone_id, reason = self.session.zone_for_points(self.page, a, b)
        if not ok:
            self.notify("不能核对", reason)
            return
        info = self.session.scale(self.page, zone_id)
        cal = info.resolved.calibration
        if cal is None or cal.method is not Method.NOMINAL:
            self.notify("不能核对", "请先在“比例”里选择图签标注的比例（如 1:250），再用已知距离核对。")
            return
        ans = self._ask_reference("核对图签比例", a, b)
        if ans is None:
            return
        new = self.session.verify(self.page, a, b, ans[0], ans[1])
        self._select_zone(zone_id)
        self._refresh_all()
        self.scale_panel.message_label.setText(derived_scale_message(new))
        self.set_tool(self.measure_tool)

    def _region_done(self, a: PagePoint, b: PagePoint) -> None:
        if self.session is None:
            return
        rect = rect_from_points(a, b)
        if rect.width <= 0 or rect.height <= 0:
            return
        label = self.ask_region_label()
        if label is None:
            return
        reg = self.session.add_region(self.page, rect, label)
        self._refresh_all()
        self._select_zone(reg.id)
        self.statusBar().showMessage(f"已建立区域“{reg.label}”：请为它设定比例（区域不会沿用整页比例）", 8000)
        self.set_tool(None)

    # ================================================================== scale panel actions
    def _zone_changed(self, _i: int) -> None:
        zid = self.scale_panel.zone_combo.currentData()
        self._current_zone = PAGE_ZONE if zid is None else zid
        self._refresh_scale_panel()
        self.view.update()

    def _select_zone(self, zone_id: str) -> None:
        c = self.scale_panel.zone_combo
        for i in range(c.count()):
            if (c.itemData(i) or PAGE_ZONE) == zone_id:
                c.setCurrentIndex(i)
                return

    def _apply_scale(self) -> None:
        if self.session is None:
            return
        n = parse_scale(self.scale_panel.scale_combo.currentText())
        if n is None:
            self.notify("比例无效", "请输入如 1:250 的比例。")
            return
        self.session.set_nominal(self.page, n, self._current_zone)
        self._refresh_all()

    def _apply_nts(self) -> None:
        if self.session is None:
            return
        self.session.set_not_to_scale(self.page, self._current_zone)
        self._refresh_all()

    def _clear_scale(self) -> None:
        if self.session is None:
            return
        self.session.clear_scale(self.page, self._current_zone)
        self._refresh_all()

    def _delete_region(self) -> None:
        if self.session is None or self._current_zone == PAGE_ZONE:
            return
        self.session.delete_region(self._current_zone)
        self._current_zone = PAGE_ZONE
        self._refresh_all()

    def _reconfirm(self) -> None:
        if self.session is None:
            return
        self.session.reconfirm_previous(self.page)
        self._refresh_all()

    def _decimals_changed(self, a: QAction) -> None:
        self.user_max = a.data()
        self._show_last()
        self._refresh_history()

    # ================================================================== history
    def _delete_measurements(self, ids: list[str]) -> None:
        for mid in ids:
            self.session.delete_measurement(mid)
            if self.last and self.last[0].id == mid:
                self.last = None
        self._show_last()
        self._refresh_history()
        self.view.update()

    def _note_edited(self, mid: str, note: str) -> None:
        self.session.set_note(mid, note)

    def _goto_measurement(self, mid: str) -> None:
        for m in self.session.history():
            if m.id == mid:
                self.set_page(m.page.page_index)
                self.last = (m, self.session.result_of(m))
                self._show_last()
                self.view.update()
                return

    def export_csv(self) -> Path | None:
        if self.session is None:
            return None
        stem = Path(self.doc.path).stem
        path = self.ask_save_path(f"{stem}_测量记录.csv")
        if not path:
            return None
        out = self.session.export_csv(path, user_max=self.user_max)
        self.statusBar().showMessage(f"已导出 {out}", 6000)
        return out

    # ================================================================== refresh
    def _refresh_all(self) -> None:
        self._refresh_zone_combo()
        self._refresh_scale_panel()
        self._refresh_history()
        self._view_changed()
        self._show_last()

    def _refresh_zone_combo(self) -> None:
        c = self.scale_panel.zone_combo
        c.blockSignals(True)
        c.clear()
        c.addItem("整页", None)
        if self.session is not None:
            for r in self.session.regions(self.page):
                c.addItem(f"区域：{r.label}", r.id)
        idx = 0
        for i in range(c.count()):
            if (c.itemData(i) or PAGE_ZONE) == self._current_zone:
                idx = i
        c.setCurrentIndex(idx)
        self._current_zone = c.itemData(idx) or PAGE_ZONE
        c.blockSignals(False)
        self.scale_panel.delete_region_btn.setEnabled(self._current_zone != PAGE_ZONE)

    def _refresh_scale_panel(self) -> None:
        sp = self.scale_panel
        enabled = self.session is not None
        for w in (sp.apply_btn, sp.nts_btn, sp.clear_btn, sp.calibrate_btn, sp.verify_btn, sp.region_btn):
            w.setEnabled(enabled)
        sp.delete_region_btn.setEnabled(enabled and self._current_zone != PAGE_ZONE)
        if not enabled:
            sp.show_status("没有打开图纸", ScaleStatus.UNSET)
            sp.reconfirm_btn.setVisible(False)
            self.sb_scale.setText("")
            self.warn_label.setText("")
            return
        info = self.session.scale(self.page, self._current_zone)
        rs = info.resolved
        cal = rs.calibration
        text = f"{info.zone_label}：{calibration_text(cal) if cal else rs.status.label_zh}"
        msg = rs.blocked_reason
        if cal is not None and not msg:
            msg = derived_scale_message(cal)
        sp.show_status(text, rs.status, msg)
        sp.verify_btn.setEnabled(cal is not None and cal.method is Method.NOMINAL)
        sp.reconfirm_btn.setVisible(rs.status is ScaleStatus.INVALID and info.previous is not None
                                    and self._current_zone == PAGE_ZONE)
        page_info = self.session.scale(self.page, PAGE_ZONE).resolved
        color = STATUS_COLORS[page_info.status]
        ptxt = calibration_text(page_info.calibration) if page_info.calibration else page_info.status.label_zh
        self.sb_scale.setText(f'<span style="color:{color}">比例 {ptxt}</span>')
        n_regions = len(self.session.regions(self.page))
        if page_info.status in (ScaleStatus.UNSET, ScaleStatus.INVALID):
            warn = page_info.blocked_reason
            if n_regions:
                warn += f"（本页有 {n_regions} 个区域，各自比例见右侧）"
            self.warn_label.setText(f'<span style="color:{color}">⚠ {warn}</span>')
        else:
            self.warn_label.setText("")

    def _refresh_history(self) -> None:
        if self.session is None:
            self.history_panel.set_rows([])
            return
        page = self.page if self.history_panel.page_only.isChecked() else None
        rows = []
        for i, m in enumerate(self.session.history(page), 1):
            r = self.session.result_of(m)
            cal = self.session.calibration_of(m)
            t = result_text(r, cal, self.user_max)
            rows.append((m.id, [
                str(i), str(m.page.page_index + 1),
                self.session.zone_label(m.page.page_index, m.zone_id or PAGE_ZONE),
                t.paper, t.real if r.real is not None else "—（" + (r.real_blocked_reason or "无") + "）",
                scale_n_text(cal.effective_n, cal.u_k) if cal is not None and cal.effective_n else t.scale,
                t.status,
            ], m.note))
        self.history_panel.set_rows(rows)

    def _show_last(self) -> None:
        if self.session is None or self.last is None:
            self.result_panel.show_result("还没有测量。选择“测量”工具，点 A 再点 B（或按住拖动）。", None)
            return
        m, _ = self.last
        r = self.session.result_of(m)
        t = result_text(r, self.session.calibration_of(m), self.user_max)
        self.result_panel.show_result(f"第 {m.page.page_index + 1} 页的最近一次测量", t)

    def _view_changed(self) -> None:
        st = self.view.state
        if st is None or self.doc is None:
            for w in (self.sb_page, self.sb_zoom, self.sb_pick, self.sb_size, self.sb_mouse):
                w.setText("")
            return
        self.sb_page.setText(f"第 {self.page + 1}/{self.doc.page_count} 页")
        self.page_spin.blockSignals(True)
        self.page_spin.setValue(self.page + 1)
        self.page_spin.blockSignals(False)
        ztxt = f"{st.zoom * 100:.4g}%"
        self.sb_zoom.setText(f"缩放 {ztxt}")
        if not self.zoom_combo.lineEdit().hasFocus():
            self.zoom_combo.setEditText(ztxt)
        # pointing precision of a two-point measurement at this zoom, on paper (k = 2)
        u = 2.0 * PT_TO_MM * math.sqrt(2.0) * st.pick_sigma_pt
        ok = u <= self.tolerance_mm
        self.sb_pick.setText(
            f'<span style="color:{"#1b5e20" if ok else "#b00020"}">'
            f'点选误差（图纸上）±{math.ceil(u * 1000 - 1e-9) / 1000:.3f} mm {"✔" if ok else "✘"}</span>'
        )
        self.sb_pick.setToolTip(tolerance_text(u, self.tolerance_mm))
        wr, hr = st.rotated_size
        self.sb_size.setText(f"页面 {paper_size_text(wr * PT_TO_MM, hr * PT_TO_MM)}")

    def _zoom_combo_activated(self, i: int) -> None:
        z = self.zoom_combo.itemData(i)
        if z:
            self.view.zoom_to(z)

    def _zoom_combo_entered(self) -> None:
        t = self.zoom_combo.currentText().replace("%", "").strip()
        try:
            z = float(t) / 100.0
        except ValueError:
            return
        self.view.zoom_to(z)
        self.view.setFocus()

    def _mouse_page(self, xy) -> None:
        if xy is None or self.view.state is None:
            self.sb_mouse.setText("")
            return
        x, y = self.view.state.rotation_transform.apply(*xy)
        self.sb_mouse.setText(f"X {x * PT_TO_MM:8.2f}  Y {y * PT_TO_MM:8.2f} mm（图纸）")

    def _render_state(self, exact: bool) -> None:
        self.sb_render.setText("" if exact else "正在渲染…")

    # ================================================================== overlays
    def _paint_overlays(self, view: PageView, p: QPainter) -> None:
        if self.session is None or view.state is None:
            return
        page = self.page
        f = p.font()
        f.setPointSizeF(9.0)
        p.setFont(f)
        # regions
        for r in self.session.regions(page):
            a = view.page_to_view(r.rect.x0, r.rect.y0)
            b = view.page_to_view(r.rect.x1, r.rect.y1)
            rect = QRectF(a, b).normalized()
            sel = r.id == self._current_zone
            pen = QPen(C_REGION, 2.0 if sel else 1.2, Qt.DashLine)
            pen.setCosmetic(True)
            p.setPen(pen)
            p.setBrush(Qt.NoBrush)
            p.drawRect(rect)
            info = self.session.scale(page, r.id).resolved
            lab = f"{r.label}：{calibration_text(info.calibration) if info.calibration else info.status.label_zh}"
            p.drawText(rect.topLeft() + QPointF(4, 14), lab)
        # calibration reference line of the selected zone
        cal = self.session.scale(page, self._current_zone).resolved.calibration
        ref = None
        if cal is not None:
            ref = cal.reference or (cal.check.reference if cal.check else None)
        if ref is not None:
            a = view.page_to_view(ref.p1.x, ref.p1.y)
            b = view.page_to_view(ref.p2.x, ref.p2.y)
            pen = QPen(C_CAL, 1.5, Qt.DashDotLine)
            pen.setCosmetic(True)
            p.setPen(pen)
            p.drawLine(a, b)
            draw_endpoint(p, a, C_CAL)
            draw_endpoint(p, b, C_CAL)
        # saved measurements on this page
        last_id = self.last[0].id if self.last else None
        for m in self.session.history(page):
            a = view.page_to_view(m.a.x, m.a.y)
            b = view.page_to_view(m.b.x, m.b.y)
            col = QColor(C_MEASURE)
            if m.id != last_id:
                col.setAlpha(150)
            pen = QPen(col, 2.0 if m.id == last_id else 1.0)
            pen.setCosmetic(True)
            p.setPen(pen)
            p.drawLine(a, b)
            draw_endpoint(p, a, col, 2.5)
            draw_endpoint(p, b, col, 2.5)
            if m.id == last_id:
                r = self.session.result_of(m)
                lab = quantity_text(r.real, "mm", self.user_max) if r.real else quantity_text(r.paper, "mm（图纸）", self.user_max)
                mid = (a + b) / 2
                rect = p.fontMetrics().boundingRect(lab)
                box = QRectF(mid.x() + 6, mid.y() - rect.height() - 4, rect.width() + 8, rect.height() + 4)
                p.fillRect(box, QColor(255, 255, 255, 220))
                p.drawText(box, Qt.AlignCenter, lab)


def main(argv: list[str] | None = None) -> int:
    import argparse

    ap = argparse.ArgumentParser(prog="drawingscale", description="DrawingScale — PDF 图纸 A→B 测量")
    ap.add_argument("pdf", nargs="?", help="要打开的 PDF")
    ap.add_argument("--page", type=int, default=1, help="打开后显示第几页（从 1 开始）")
    ap.add_argument("--db", help="数据库文件（默认放在用户数据目录）")
    args = ap.parse_args(argv)
    QApplication.setHighDpiScaleFactorRoundingPolicy(Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
    app = QApplication.instance() or QApplication(sys.argv[:1])
    app.setApplicationName("DrawingScale")
    w = MainWindow(Store(args.db) if args.db else None)
    w.show()
    if args.pdf:
        w.open_file(args.pdf, max(0, args.page - 1))
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
