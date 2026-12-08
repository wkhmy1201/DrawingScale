"""PageView: displays one PDF page; converts mouse positions to page coordinates.

Accuracy rules implemented here:
* The mouse position (QMouseEvent.position(), float logical px) is converted to
  page coordinates immediately with ViewState.to_page (float64). Nothing is ever
  measured in screen pixels.
* Pan is snapped to whole DEVICE pixels, so rendered tiles land on exact device
  pixel positions (no resampling shift between image and overlay).
* While a tool is active the OS cursor is hidden and a crosshair is drawn at
  exactly the point that will be picked, so what you see is what is measured.
* Picking is refused while the visible image is not fully rendered at the
  current zoom (a stale, rescaled image could mislead the eye).
"""

from __future__ import annotations

import math
from dataclasses import replace

from PySide6.QtCore import QEvent, QPointF, QRectF, Qt, Signal
from PySide6.QtGui import QColor, QCursor, QImage, QPainter, QPen
from PySide6.QtWidgets import QWidget

from drawingscale.core.model import PagePoint
from drawingscale.core.view import MAX_ZOOM, MIN_ZOOM, ViewState
from drawingscale.pdf.backend import PdfBackend, PdfDocument
from drawingscale.pdf.render import TileKey, TileRenderer, tiles_for_view

ZOOM_STEP = 1.25
BG = QColor(96, 96, 96)


class Tool:
    """Base class for interactive tools (measure, calibrate, region)."""

    wants_crosshair = True

    def press(self, view: "PageView", pos: QPointF, button, modifiers) -> bool:
        return False

    def move(self, view: "PageView", pos: QPointF, modifiers) -> None:
        pass

    def release(self, view: "PageView", pos: QPointF, button, modifiers) -> None:
        pass

    def cancel(self, view: "PageView") -> None:
        pass

    def paint(self, view: "PageView", p: QPainter) -> None:
        pass


class PageView(QWidget):
    viewChanged = Signal()  # zoom / pan / page changed
    pageChanged = Signal(int)
    mousePage = Signal(object)  # (x_pt, y_pt) in page coords, or None
    renderStateChanged = Signal(bool)  # True when the visible image is exact
    pickRefused = Signal(str)
    _tileReady = Signal(object)

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.StrongFocus)
        self.setAttribute(Qt.WA_OpaquePaintEvent, True)
        self.setMinimumSize(200, 150)
        self.backend: PdfBackend | None = None
        self.doc: PdfDocument | None = None
        self.renderer: TileRenderer | None = None
        self.page_index = 0
        self.state: ViewState | None = None
        self.tool: Tool | None = None
        self.overlays: list = []  # callables (view, painter)
        self._qimages: dict[TileKey, QImage] = {}
        self._pan_anchor: QPointF | None = None
        self._space = False
        self._needs_fit = True
        self._mouse: QPointF | None = None
        self._exact = False
        self._tileReady.connect(self._on_tile_ready)

    # ------------------------------------------------------------------ document
    def set_document(self, backend: PdfBackend, doc: PdfDocument, page: int = 0) -> None:
        self.close_document()
        self.backend = backend
        self.doc = doc
        self.renderer = TileRenderer(backend, doc.path, on_ready=self._tileReady.emit)
        self.set_page(page)

    def close_document(self) -> None:
        if self.renderer is not None:
            self.renderer.close()
        self.renderer = None
        self.doc = None
        self.state = None
        self._qimages.clear()

    def set_page(self, index: int) -> None:
        if self.doc is None:
            return
        index = max(0, min(self.doc.page_count - 1, index))
        if self.tool is not None:
            self.tool.cancel(self)
        info = self.doc.page_info(index)
        self.page_index = index
        self.state = ViewState(info.width, info.height, info.rotation)
        self._qimages.clear()
        self._needs_fit = True
        if self.width() > 0 and self.isVisible():
            self.fit()
        self.pageChanged.emit(index)
        self.viewChanged.emit()

    # ------------------------------------------------------------------ view state
    def dpr(self) -> float:
        return float(self.devicePixelRatioF())

    def _snap(self, st: ViewState) -> ViewState:
        """Clamp so the page stays reachable; snap pan to whole device pixels."""
        st = st.clamped(self.width(), self.height())
        d = self.dpr()
        return replace(st, pan_x=round(st.pan_x * d) / d, pan_y=round(st.pan_y * d) / d)

    def set_state(self, st: ViewState) -> None:
        self.state = self._snap(st)
        self._request_tiles()
        self.update()
        self.viewChanged.emit()

    def fit(self) -> None:
        if self.state is None:
            return
        self._needs_fit = False
        self.set_state(self.state.fitted(self.width(), self.height()))

    def zoom_to(self, zoom: float, anchor: QPointF | None = None) -> None:
        if self.state is None:
            return
        a = anchor or QPointF(self.width() / 2.0, self.height() / 2.0)
        self.set_state(self.state.with_zoom_about(a.x(), a.y(), zoom))

    def zoom_by(self, factor: float, anchor: QPointF | None = None) -> None:
        if self.state is not None:
            self.zoom_to(self.state.zoom * factor, anchor)

    def pan_by(self, dx: float, dy: float) -> None:
        if self.state is not None:
            self.set_state(self.state.panned(dx, dy))

    # ------------------------------------------------------------------ picking
    def is_exact(self) -> bool:
        return self._exact

    def pick(self, pos: QPointF) -> PagePoint | None:
        """Page point under ``pos`` (logical px), with its 1-sigma pointing error."""
        if self.state is None:
            return None
        if not self._exact:
            self.pickRefused.emit("正在渲染，请稍候再点选")
            return None
        x, y = self.state.to_page(pos.x(), pos.y())
        return PagePoint(x, y, self.state.pick_sigma_pt)

    def page_to_view(self, x: float, y: float) -> QPointF:
        vx, vy = self.state.to_view(x, y)
        return QPointF(vx, vy)

    def set_tool(self, tool: Tool | None) -> None:
        if self.tool is not None:
            self.tool.cancel(self)
        self.tool = tool
        self._update_cursor()
        self.update()

    def _update_cursor(self) -> None:
        if self._space or self._pan_anchor is not None:
            self.setCursor(Qt.ClosedHandCursor if self._pan_anchor else Qt.OpenHandCursor)
        elif self.tool is not None and self.tool.wants_crosshair:
            self.setCursor(Qt.BlankCursor)
        else:
            self.setCursor(Qt.ArrowCursor)

    # ------------------------------------------------------------------ tiles
    def _visible_keys(self) -> list[TileKey]:
        st = self.state
        d = self.dpr()
        s = st.render_scale(d)
        wr, hr = st.rotated_size
        x0 = -st.pan_x * d
        y0 = -st.pan_y * d
        return tiles_for_view(
            self.page_index, s, wr * s, hr * s, x0, y0, x0 + self.width() * d, y0 + self.height() * d
        )

    def _request_tiles(self) -> None:
        if self.renderer is None or self.state is None:
            return
        self.renderer.request(self._visible_keys())

    def _on_tile_ready(self, key: TileKey) -> None:
        if self.state is not None and key.page == self.page_index:
            self.update()

    def _qimage(self, key: TileKey) -> QImage | None:
        q = self._qimages.get(key)
        if q is not None:
            return q
        img = self.renderer.get(key) if self.renderer else None
        if img is None:
            return None
        q = QImage(img.samples, img.width, img.height, img.stride, QImage.Format_RGB888).copy()
        q.setDevicePixelRatio(self.dpr())
        q.setText("x0", str(img.x0))
        q.setText("y0", str(img.y0))
        if len(self._qimages) > 400:
            self._qimages.clear()
        self._qimages[key] = q
        return q

    # ------------------------------------------------------------------ painting
    def paintEvent(self, ev) -> None:  # noqa: N802
        p = QPainter(self)
        p.fillRect(self.rect(), BG)
        if self.state is None:
            p.setPen(QColor(230, 230, 230))
            p.drawText(self.rect(), Qt.AlignCenter, "打开一个 PDF 图纸（Ctrl+O）")
            p.end()
            return
        st = self.state
        d = self.dpr()
        x, y, w, h = st.view_rect_of_page()
        p.fillRect(QRectF(x, y, w, h), Qt.white)
        exact = True
        keys = self._visible_keys()
        for key in keys:
            q = self._qimage(key)
            if q is None:
                exact = False
                continue
            x0 = int(q.text("x0"))
            y0 = int(q.text("y0"))
            p.drawImage(QPointF(st.pan_x + x0 / d, st.pan_y + y0 / d), q)
        if self.renderer is not None and self.renderer.error is not None:
            exact = False
        if exact != self._exact:
            self._exact = exact
            self.renderStateChanged.emit(exact)
        p.setRenderHint(QPainter.Antialiasing, True)
        for ov in self.overlays:
            ov(self, p)
        if self.tool is not None:
            self.tool.paint(self, p)
            if self.tool.wants_crosshair and self._mouse is not None and self._pan_anchor is None:
                self._paint_crosshair(p, self._mouse)
        p.end()

    def _paint_crosshair(self, p: QPainter, c: QPointF) -> None:
        """Crosshair centred EXACTLY on the point that a click would pick."""
        gap, arm = 4.0, 14.0
        for color, width in ((QColor(255, 255, 255, 200), 3.0), (QColor(220, 0, 0), 1.0)):
            pen = QPen(color, width)
            pen.setCosmetic(True)
            p.setPen(pen)
            p.drawLine(QPointF(c.x() - arm, c.y()), QPointF(c.x() - gap, c.y()))
            p.drawLine(QPointF(c.x() + gap, c.y()), QPointF(c.x() + arm, c.y()))
            p.drawLine(QPointF(c.x(), c.y() - arm), QPointF(c.x(), c.y() - gap))
            p.drawLine(QPointF(c.x(), c.y() + gap), QPointF(c.x(), c.y() + arm))
        pen = QPen(QColor(220, 0, 0), 1.0)
        pen.setCosmetic(True)
        p.setPen(pen)
        p.drawPoint(c)

    # ------------------------------------------------------------------ events
    def showEvent(self, ev) -> None:  # noqa: N802
        super().showEvent(ev)
        if self._needs_fit and self.state is not None:
            self.fit()

    def resizeEvent(self, ev) -> None:  # noqa: N802
        super().resizeEvent(ev)
        if self.state is None:
            return
        if self._needs_fit:
            self.fit()
        else:
            self.set_state(self.state)

    def changeEvent(self, ev) -> None:  # noqa: N802
        super().changeEvent(ev)
        if ev.type() == QEvent.DevicePixelRatioChange and self.state is not None:
            self._qimages.clear()
            self.set_state(self.state)

    def wheelEvent(self, ev) -> None:  # noqa: N802
        if self.state is None:
            return
        pd = ev.pixelDelta()
        ctrl = bool(ev.modifiers() & (Qt.ControlModifier | Qt.MetaModifier))
        if not pd.isNull() and not ctrl:
            self.pan_by(pd.x(), pd.y())  # trackpad two-finger scroll
        else:
            steps = ev.angleDelta().y() / 120.0
            if steps:
                self.zoom_by(ZOOM_STEP ** steps, ev.position())
        self._mouse_moved(ev.position())
        ev.accept()

    def event(self, ev) -> bool:  # noqa: D401
        if ev.type() == QEvent.NativeGesture and self.state is not None:
            if ev.gestureType() == Qt.ZoomNativeGesture:
                self.zoom_by(1.0 + ev.value(), ev.position())
                return True
        return super().event(ev)

    def mousePressEvent(self, ev) -> None:  # noqa: N802
        self.setFocus()
        pos = ev.position()
        if ev.button() == Qt.MiddleButton or (ev.button() == Qt.LeftButton and (self._space or self.tool is None)):
            self._pan_anchor = pos
            self._update_cursor()
            return
        if self.tool is not None and self.state is not None:
            self.tool.press(self, pos, ev.button(), ev.modifiers())
            self.update()

    def mouseMoveEvent(self, ev) -> None:  # noqa: N802
        pos = ev.position()
        if self._pan_anchor is not None:
            d = pos - self._pan_anchor
            self._pan_anchor = pos
            self.pan_by(d.x(), d.y())
        elif self.tool is not None and self.state is not None:
            self.tool.move(self, pos, ev.modifiers())
        self._mouse_moved(pos)

    def mouseReleaseEvent(self, ev) -> None:  # noqa: N802
        if self._pan_anchor is not None:
            self._pan_anchor = None
            self._update_cursor()
            return
        if self.tool is not None and self.state is not None:
            self.tool.release(self, ev.position(), ev.button(), ev.modifiers())
            self.update()

    def leaveEvent(self, ev) -> None:  # noqa: N802
        self._mouse = None
        self.mousePage.emit(None)
        self.update()

    def _mouse_moved(self, pos: QPointF) -> None:
        self._mouse = QPointF(pos)
        if self.state is not None:
            self.mousePage.emit(self.state.to_page(pos.x(), pos.y()))
        self.update()

    def keyPressEvent(self, ev) -> None:  # noqa: N802
        k = ev.key()
        if k == Qt.Key_Space and not ev.isAutoRepeat():
            self._space = True
            self._update_cursor()
        elif k == Qt.Key_Escape and self.tool is not None:
            self.tool.cancel(self)
            self.update()
        elif k in (Qt.Key_PageDown,):
            self.set_page(self.page_index + 1)
        elif k in (Qt.Key_PageUp,):
            self.set_page(self.page_index - 1)
        elif k in (Qt.Key_Plus, Qt.Key_Equal):
            self.zoom_by(ZOOM_STEP)
        elif k == Qt.Key_Minus:
            self.zoom_by(1 / ZOOM_STEP)
        elif k == Qt.Key_0 and ev.modifiers() & (Qt.ControlModifier | Qt.MetaModifier):
            self.fit()
        elif k == Qt.Key_Shift and self.tool is not None and self._mouse is not None:
            self.tool.move(self, self._mouse, ev.modifiers())
            self.update()
        else:
            super().keyPressEvent(ev)

    def keyReleaseEvent(self, ev) -> None:  # noqa: N802
        if ev.key() == Qt.Key_Space and not ev.isAutoRepeat():
            self._space = False
            self._update_cursor()
        elif ev.key() == Qt.Key_Shift and self.tool is not None and self._mouse is not None:
            self.tool.move(self, self._mouse, ev.modifiers())
            self.update()
        else:
            super().keyReleaseEvent(ev)


def zoom_levels() -> list[float]:
    """Preset zoom levels from 10 % to 6400 %."""
    out = []
    z = MIN_ZOOM
    for v in (0.1, 0.125, 0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0, 8.0, 12.0, 16.0, 24.0, 32.0, 48.0, 64.0):
        if MIN_ZOOM <= v <= MAX_ZOOM:
            out.append(v)
    return out
