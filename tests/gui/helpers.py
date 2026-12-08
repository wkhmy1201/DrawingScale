"""Helpers for GUI tests: wait for rendering, find marks on screen, send mouse input."""

from __future__ import annotations

import numpy as np
from PySide6.QtCore import QEvent, QPointF, Qt
from PySide6.QtGui import QImage, QMouseEvent
from PySide6.QtWidgets import QApplication

from tests.imaging import cross_center_px, line_cross_center_px


def wait_exact(qtbot, view, timeout=20000) -> None:
    def ok():
        view.repaint()
        return view.is_exact()

    qtbot.waitUntil(ok, timeout=timeout)


def grab_rgb(view, page_only: bool = True) -> tuple[np.ndarray, float]:
    """Screen image of the widget as RGB array (device pixels) and its DPR.

    ``page_only`` hides our own drawings (crosshair, tool preview, overlays) so
    that only the rendered PDF is analysed.
    """
    saved = (view.tool, view.overlays, view._mouse)
    if page_only:
        view.tool, view.overlays, view._mouse = None, [], None
    try:
        pm = view.grab()
    finally:
        view.tool, view.overlays, view._mouse = saved
    img = pm.toImage().convertToFormat(QImage.Format_RGB888)
    w, h, bpl = img.width(), img.height(), img.bytesPerLine()
    a = np.frombuffer(img.constBits(), dtype=np.uint8, count=bpl * h).reshape(h, bpl)
    return a[:, : w * 3].reshape(h, w, 3).copy(), float(pm.devicePixelRatio())


def _window(rgb, expected_view: QPointF, dpr: float, radius_px: float):
    cx_dev = expected_view.x() * dpr
    cy_dev = expected_view.y() * dpr
    r = int(radius_px * dpr)
    x0 = max(0, int(cx_dev) - r)
    y0 = max(0, int(cy_dev) - r)
    return rgb[y0: int(cy_dev) + r, x0: int(cx_dev) + r], x0, y0


def find_mark_on_screen(view, expected_view: QPointF, radius_px: float = 30.0) -> QPointF:
    """Locate a blue reference cross near ``expected_view``; LOGICAL widget coords."""
    rgb, dpr = grab_rgb(view)
    sub, x0, y0 = _window(rgb, expected_view, dpr, radius_px)
    sx, sy = cross_center_px(sub)
    return QPointF((x0 + sx) / dpr, (y0 + sy) / dpr)


def find_line_cross_on_screen(view, expected_view: QPointF, radius_px: float = 20.0,
                              exclude_px: float = 5.0) -> QPointF:
    """Locate the crossing of two thin black grid lines near ``expected_view``."""
    rgb, dpr = grab_rgb(view)
    sub, x0, y0 = _window(rgb, expected_view, dpr, radius_px)
    sx, sy = line_cross_center_px(sub, exclude_px * dpr)
    return QPointF((x0 + sx) / dpr, (y0 + sy) / dpr)


# ---------------------------------------------------------------------- mouse input
def _send(view, etype, pos: QPointF, button, buttons, mods) -> None:
    gp = view.mapToGlobal(pos)
    QApplication.sendEvent(view, QMouseEvent(etype, QPointF(pos), QPointF(gp), button, buttons, mods))


def mouse_move(view, pos: QPointF, mods=Qt.NoModifier, buttons=Qt.NoButton) -> None:
    _send(view, QEvent.MouseMove, pos, Qt.NoButton, buttons, mods)


def click(view, pos: QPointF, mods=Qt.NoModifier, button=Qt.LeftButton) -> None:
    """Move there, press, release — float (sub-pixel) logical coordinates."""
    mouse_move(view, pos, mods)
    _send(view, QEvent.MouseButtonPress, pos, button, button, mods)
    _send(view, QEvent.MouseButtonRelease, pos, button, Qt.NoButton, mods)


def drag(view, p1: QPointF, p2: QPointF, mods=Qt.NoModifier, steps: int = 6) -> None:
    mouse_move(view, p1, mods)
    _send(view, QEvent.MouseButtonPress, p1, Qt.LeftButton, Qt.LeftButton, mods)
    for i in range(1, steps + 1):
        t = i / steps
        mouse_move(view, QPointF(p1.x() + (p2.x() - p1.x()) * t, p1.y() + (p2.y() - p1.y()) * t),
                   mods, Qt.LeftButton)
    _send(view, QEvent.MouseButtonRelease, p2, Qt.LeftButton, Qt.NoButton, mods)


def center_on(qtbot, view, page_xy, zoom: float) -> None:
    """Zoom and pan so that ``page_xy`` is near the middle of the view; wait for render."""
    view.zoom_to(zoom)
    vp = view.page_to_view(*page_xy)
    view.pan_by(view.width() / 2.0 - vp.x(), view.height() / 2.0 - vp.y())
    wait_exact(qtbot, view)


def seen(qtbot, view, page_xy, zoom: float, kind: str) -> QPointF:
    """Bring a point on screen and return where it is SEEN (detected in the pixels)."""
    center_on(qtbot, view, page_xy, zoom)
    expected = view.page_to_view(*page_xy)
    if kind == "mark":
        return find_mark_on_screen(view, expected)
    return find_line_cross_on_screen(view, expected)
