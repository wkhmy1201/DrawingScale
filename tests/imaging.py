"""Locate reference marks in rendered images (for alignment / end-to-end tests).

Marks are blue crosses (0 0 1 RG). The centre of a cross is found from the
column profile (vertical bar) and row profile (horizontal bar) of "blueness",
with sub-pixel precision via a weighted centroid.
"""

from __future__ import annotations

import numpy as np


def blueness(rgb: np.ndarray) -> np.ndarray:
    """0..1 measure of how blue each pixel is (white/black/grey -> 0)."""
    r = rgb[..., 0].astype(np.float64)
    g = rgb[..., 1].astype(np.float64)
    b = rgb[..., 2].astype(np.float64)
    return np.clip((b - np.maximum(r, g)) / 255.0, 0.0, 1.0)


def _peak_centroid(profile: np.ndarray) -> float:
    base = float(np.median(profile))
    p = profile - base
    p[p < 0.5 * p.max()] = 0.0
    if p.sum() <= 0:
        raise ValueError("no mark found")
    idx = np.arange(p.size, dtype=np.float64) + 0.5  # pixel centres
    return float((p * idx).sum() / p.sum())


def cross_center_px(rgb: np.ndarray) -> tuple[float, float]:
    """Centre of a blue cross, in pixel units of ``rgb`` (0 = left edge of column 0)."""
    w = blueness(rgb)
    if w.max() <= 0:
        raise ValueError("no blue pixels")
    cx = _peak_centroid(w.sum(axis=0))
    cy = _peak_centroid(w.sum(axis=1))
    return cx, cy


def to_array(samples: bytes, width: int, height: int, stride: int, channels: int = 3) -> np.ndarray:
    a = np.frombuffer(samples, dtype=np.uint8).reshape(height, stride)
    return a[:, : width * channels].reshape(height, width, channels)


def darkness(rgb: np.ndarray) -> np.ndarray:
    """0..1 darkness of grey/black ink; coloured pixels count less."""
    f = rgb.astype(np.float64)
    mean = f.mean(axis=2)
    sat = (f.max(axis=2) - f.min(axis=2)) / 255.0
    return np.clip(1.0 - mean / 255.0, 0.0, 1.0) * (1.0 - sat)


def line_cross_center_px(rgb: np.ndarray, exclude_px: float) -> tuple[float, float]:
    """Crossing point of a vertical and a horizontal dark line near the image centre.

    x comes from the column profile of rows away from the centre band (only the
    vertical line is there), y from the row profile of columns away from it.
    """
    w = darkness(rgb)
    h, wd = w.shape
    rows = np.abs(np.arange(h) + 0.5 - h / 2.0) > exclude_px
    cols = np.abs(np.arange(wd) + 0.5 - wd / 2.0) > exclude_px
    cx = _peak_centroid(w[rows, :].sum(axis=0))
    cy = _peak_centroid(w[:, cols].sum(axis=1))
    return cx, cy
