"""Lengths, components and uncertainties of an A->B measurement.

All inputs are page coordinates (pt). Nothing here knows about screens.

Uncertainty model (docs/MATH.md, section 4):
    each picked point has an isotropic 1-sigma pointing error s (pt, per axis)
    var(L_paper) = sA^2 + sB^2                                 (pt^2)
    sigma(L_real) = sqrt( k^2 (sA^2 + sB^2) + (L_real * u_k)^2 )
    displayed  U = COVERAGE_K * sigma                         (k = 2, ~95 %)
The tolerance check expresses U on PAPER (divide by the scale) and compares it
with the paper tolerance (default 0.3 mm, user requirement 2026-12-08).
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from .affine import normalize_rotation, page_rotation
from .calibration import COVERAGE_K, Calibration, ScaleStatus
from .model import PagePoint
from .units import PT_TO_MM

#: Maximum allowed expanded uncertainty on paper (mm). User requirement.
DEFAULT_PAPER_TOLERANCE_MM = 0.3


@dataclass(frozen=True, slots=True)
class Quantity:
    """A length in mm with its 1-sigma uncertainty (None = not quantifiable)."""

    value: float
    sigma: float | None

    @property
    def expanded(self) -> float | None:
        return None if self.sigma is None else COVERAGE_K * self.sigma


@dataclass(frozen=True, slots=True)
class ResolvedScale:
    """The scale that applies to a measurement, after page/region/validity checks."""

    status: ScaleStatus
    calibration: Calibration | None = None
    zone_label: str = ""  # "" = page-level scale
    blocked_reason: str = ""  # set when real length must not be shown

    @staticmethod
    def unset() -> "ResolvedScale":
        return ResolvedScale(ScaleStatus.UNSET, None, "", "本页未设定比例")

    @staticmethod
    def blocked(reason: str, status: ScaleStatus = ScaleStatus.UNSET) -> "ResolvedScale":
        return ResolvedScale(status, None, "", reason)


@dataclass(frozen=True, slots=True)
class MeasurementResult:
    rotation: int
    length_pt: float
    paper: Quantity
    paper_dx: Quantity
    paper_dy: Quantity
    real: Quantity | None
    real_dx: Quantity | None
    real_dy: Quantity | None
    status: ScaleStatus
    scale_verified: bool
    effective_n: float | None
    nominal_n: float | None
    real_blocked_reason: str
    #: expanded (k=2) uncertainty expressed on paper, incl. scale uncertainty when known
    paper_equiv_expanded_mm: float
    tolerance_mm: float
    within_tolerance: bool


def display_components(a: PagePoint, b: PagePoint, rotation: int) -> tuple[float, float]:
    """|dX|, |dY| (pt) along the DISPLAYED page axes (after /Rotate).

    The rotation's linear part has coefficients 0/+-1, so this is exact.
    """
    r = page_rotation(normalize_rotation(rotation), 1.0, 1.0)
    dx, dy = r.apply_vector(b.x - a.x, b.y - a.y)
    return abs(dx), abs(dy)


def axis_locked(a: PagePoint, bx: float, by: float, rotation: int) -> tuple[float, float]:
    """Shift-lock: move B so that A->B is horizontal or vertical ON SCREEN.

    Done in page space. The displayed axes are the page axes after /Rotate; the
    rotation's linear part is a signed permutation, so the locked component is
    exactly zero in the displayed frame. The dominant displayed component wins.
    """
    r = page_rotation(normalize_rotation(rotation), 1.0, 1.0)
    dx, dy = r.apply_vector(bx - a.x, by - a.y)
    if abs(dx) >= abs(dy):
        dy = 0.0
    else:
        dx = 0.0
    inv = r.inverse()
    ux, uy = inv.apply_vector(dx, dy)
    return a.x + ux, a.y + uy


def _real_sigma(k: float, s2: float, length_pt: float, u_k: float | None) -> float:
    pointing = k * k * s2
    if u_k is None:
        return math.sqrt(pointing)
    scale_term = k * length_pt * u_k
    return math.sqrt(pointing + scale_term * scale_term)


def compute(
    a: PagePoint,
    b: PagePoint,
    rotation: int,
    scale: ResolvedScale,
    tolerance_mm: float = DEFAULT_PAPER_TOLERANCE_MM,
) -> MeasurementResult:
    rotation = normalize_rotation(rotation)
    length_pt = math.hypot(b.x - a.x, b.y - a.y)
    dx_pt, dy_pt = display_components(a, b, rotation)
    s2 = a.sigma * a.sigma + b.sigma * b.sigma
    sp = math.sqrt(s2)

    paper = Quantity(length_pt * PT_TO_MM, sp * PT_TO_MM)
    paper_dx = Quantity(dx_pt * PT_TO_MM, sp * PT_TO_MM)
    paper_dy = Quantity(dy_pt * PT_TO_MM, sp * PT_TO_MM)

    cal = scale.calibration
    real = real_dx = real_dy = None
    reason = scale.blocked_reason
    verified = False
    eff_n = nom_n = None
    u_k = None

    if scale.status.shows_real_length and not reason:
        if cal is None or cal.k_mm_per_pt is None:
            reason = "比例数据缺失"
        else:
            k = cal.k_mm_per_pt
            u_k = cal.u_k if scale.status is ScaleStatus.VERIFIED else None
            verified = scale.status is ScaleStatus.VERIFIED and u_k is not None
            real = Quantity(k * length_pt, _real_sigma(k, s2, length_pt, u_k))
            real_dx = Quantity(k * dx_pt, _real_sigma(k, s2, dx_pt, u_k))
            real_dy = Quantity(k * dy_pt, _real_sigma(k, s2, dy_pt, u_k))
            eff_n = cal.effective_n
            nom_n = cal.nominal_n
    elif not reason:
        reason = {
            ScaleStatus.UNSET: "本页未设定比例",
            ScaleStatus.NOT_TO_SCALE: "本页/区域不按比例（NOT TO SCALE）",
            ScaleStatus.INVALID: "比例已失效（文件或页面已改变），需重新确认",
        }.get(scale.status, "不能计算真实长度")
    if cal is not None and nom_n is None:
        nom_n = cal.nominal_n

    scale_var = 0.0 if u_k is None else (length_pt * u_k) ** 2
    paper_equiv = COVERAGE_K * PT_TO_MM * math.sqrt(s2 + scale_var)

    return MeasurementResult(
        rotation=rotation,
        length_pt=length_pt,
        paper=paper,
        paper_dx=paper_dx,
        paper_dy=paper_dy,
        real=real,
        real_dx=real_dx,
        real_dy=real_dy,
        status=scale.status,
        scale_verified=verified,
        effective_n=eff_n,
        nominal_n=nom_n,
        real_blocked_reason="" if real is not None else reason,
        paper_equiv_expanded_mm=paper_equiv,
        tolerance_mm=tolerance_mm,
        within_tolerance=paper_equiv <= tolerance_mm,
    )
