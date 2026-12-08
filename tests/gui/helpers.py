"""Helpers for GUI tests: wait for rendering, find marks on screen."""

from __future__ import annotations

import numpy as np
from PySide6.QtCore import QPointF
from PySide6.QtGui import QImage

from tests.imaging import cross_center_px


def wait_exact(qtbot, view, timeout=20000) -> None:
    def ok():
        view.repaint()
        return view.is_exact()

    qtbot.waitUntil(ok, timeout=timeout)


def grab_rgb(view) -> tuple[np.ndarray, float]:
    """Screen image of the widget as RGB array (device pixels) and its DPR."""
    pm = view.grab()
    img = pm.toImage().convertToFormat(QImage.Format_RGB888)
    w, h, bpl = img.width(), img.height(), img.bytesPerLine()
    a = np.frombuffer(img.constBits(), dtype=np.uint8, count=bpl * h).reshape(h, bpl)
    return a[:, : w * 3].reshape(h, w, 3).copy(), float(pm.devicePixelRatio())


def find_mark_on_screen(view, expected_view: QPointF, radius_px: float = 30.0) -> QPointF:
    """Locate a blue reference cross near ``expected_view`` in the widget's screen image.

    Returns its centre in LOGICAL widget coordinates.
    """
    rgb, dpr = grab_rgb(view)
    cx_dev = expected_view.x() * dpr
    cy_dev = expected_view.y() * dpr
    r = int(radius_px * dpr)
    x0 = max(0, int(cx_dev) - r)
    y0 = max(0, int(cy_dev) - r)
    sub = rgb[y0: int(cy_dev) + r, x0: int(cx_dev) + r]
    sx, sy = cross_center_px(sub)
    return QPointF((x0 + sx) / dpr, (y0 + sy) / dpr)
