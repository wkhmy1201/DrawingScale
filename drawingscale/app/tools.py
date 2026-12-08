"""Interactive tools: two-point line (measure / calibrate / verify) and rectangle (region).

Both modes are supported:
* press - drag - release   (B = release point)
* click, then click again  (B = second press point)
Esc cancels. Holding Shift locks the line horizontal/vertical ON SCREEN; the
lock is applied in page space (core.measure.axis_locked), never in pixels.

Final points come from PageView.pick(), which refuses while the image is not
fully rendered; the live preview uses the same page transform but is never
stored.
"""

from __future__ import annotations

import math
from typing import Callable

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPen

from drawingscale.app.viewer import PageView, Tool
from drawingscale.core.measure import axis_locked
from drawingscale.core.model import PagePoint, RectPt

#: press->release movement (logical px) above which a gesture counts as a drag
DRAG_THRESHOLD_PX = 4.0


class TwoPointTool(Tool):
    """Collects A and B in page coordinates and reports them via callbacks."""

    def __init__(
        self,
        name: str,
        color: QColor,
        on_done: Callable[[PagePoint, PagePoint], None],
        on_preview: Callable[[PagePoint, PagePoint | None], None] | None = None,
        shape: str = "line",
        allow_lock: bool = True,
    ) -> None:
        self.name = name
        self.color = QColor(color)
        self.on_done = on_done
        self.on_preview = on_preview
        self.shape = shape
        self.allow_lock = allow_lock and shape == "line"
        self.a: PagePoint | None = None
        self._press_pos: QPointF | None = None
        self._dragging = False
        self._preview_b: tuple[float, float] | None = None

    # ------------------------------------------------------------------ helpers
    @property
    def active(self) -> bool:
        return self.a is not None

    def _locked(self, view: PageView, x: float, y: float, modifiers) -> tuple[float, float]:
        if self.allow_lock and self.a is not None and (modifiers & Qt.ShiftModifier):
            return axis_locked(self.a, x, y, view.state.rotation)
        return x, y

    def _final_b(self, view: PageView, pos: QPointF, modifiers) -> PagePoint | None:
        p = view.pick(pos)
        if p is None:
            return None
        x, y = self._locked(view, p.x, p.y, modifiers)
        return PagePoint(x, y, p.sigma)

    def _finish(self, view: PageView, b: PagePoint) -> None:
        a = self.a
        self.reset()
        if a is not None and (a.x != b.x or a.y != b.y):
            self.on_done(a, b)
        view.update()

    def reset(self) -> None:
        self.a = None
        self._press_pos = None
        self._dragging = False
        self._preview_b = None

    # ------------------------------------------------------------------ events
    def press(self, view: PageView, pos: QPointF, button, modifiers) -> bool:
        if button != Qt.LeftButton:
            if button == Qt.RightButton and self.active:
                self.cancel(view)
                return True
            return False
        if self.a is None:
            p = view.pick(pos)
            if p is None:
                return True
            self.a = p
            self._press_pos = QPointF(pos)
            self._dragging = True
            self._preview_b = (p.x, p.y)
            if self.on_preview:
                self.on_preview(self.a, None)
            return True
        # second click of click-click mode
        b = self._final_b(view, pos, modifiers)
        if b is not None:
            self._finish(view, b)
        return True

    def move(self, view: PageView, pos: QPointF, modifiers) -> None:
        if self.a is None:
            return
        x, y = view.state.to_page(pos.x(), pos.y())
        x, y = self._locked(view, x, y, modifiers)
        self._preview_b = (x, y)
        if self.on_preview:
            self.on_preview(self.a, PagePoint(x, y, view.state.pick_sigma_pt))

    def release(self, view: PageView, pos: QPointF, button, modifiers) -> None:
        if button != Qt.LeftButton or self.a is None or not self._dragging:
            return
        self._dragging = False
        d = pos - self._press_pos
        if math.hypot(d.x(), d.y()) > DRAG_THRESHOLD_PX:
            b = self._final_b(view, pos, modifiers)
            if b is not None:
                self._finish(view, b)
            else:
                self._dragging = False  # keep A; user can click B once rendered
        # else: a click -> wait for the second click

    def cancel(self, view: PageView) -> None:
        was = self.active
        self.reset()
        if was and self.on_preview:
            self.on_preview(None, None)
        view.update()

    # ------------------------------------------------------------------ painting
    def paint(self, view: PageView, p: QPainter) -> None:
        if self.a is None or self._preview_b is None:
            return
        a = view.page_to_view(self.a.x, self.a.y)
        b = view.page_to_view(*self._preview_b)
        pen = QPen(self.color, 1.5)
        pen.setCosmetic(True)
        p.setPen(pen)
        if self.shape == "rect":
            pen.setStyle(Qt.DashLine)
            p.setPen(pen)
            p.drawRect(QRectF(a, b).normalized())
        else:
            p.drawLine(a, b)
        draw_endpoint(p, a, self.color)


def draw_endpoint(p: QPainter, c: QPointF, color: QColor, r: float = 3.0) -> None:
    pen = QPen(color, 1.0)
    pen.setCosmetic(True)
    p.setPen(pen)
    p.setBrush(Qt.NoBrush)
    p.drawEllipse(c, r, r)


def rect_from_points(a: PagePoint, b: PagePoint) -> RectPt:
    return RectPt(a.x, a.y, b.x, b.y)
