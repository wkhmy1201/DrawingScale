"""Text shown to the user for a measurement (no Qt; used by panels, CSV and tests).

Every number is rounded here and only here (display only). Decimals never
exceed what the expanded uncertainty supports (units.effective_decimals).
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from .calibration import COVERAGE_K, Calibration, Method, ScaleStatus
from .measure import MeasurementResult, Quantity
from .units import (
    decimals_for_uncertainty,
    format_number,
    format_with_uncertainty,
    nearest_iso_size,
)

#: decimals used when a quantity has no uncertainty at all (exact input)
EXACT_FALLBACK_DECIMALS = 3


def quantity_text(q: Quantity | None, unit: str = "mm", user_max: int | None = None) -> str:
    """'113 100 ± 40 mm' (± is the expanded uncertainty, k = 2)."""
    if q is None:
        return "—"
    u = q.expanded
    if u is None or u == 0.0 or not math.isfinite(u):
        v, _, _ = format_with_uncertainty(q.value, None, user_max, EXACT_FALLBACK_DECIMALS)
        return f"{v} {unit}"
    v, ut, _ = format_with_uncertainty(q.value, u, user_max)
    return f"{v} ± {ut} {unit}"


def scale_n_text(n: float | None, u_rel: float | None = None) -> str:
    """'1:250'; a derived N is shown with the decimals its uncertainty supports."""
    if n is None:
        return "—"
    if u_rel is not None and u_rel > 0:
        d = max(0, decimals_for_uncertainty(COVERAGE_K * u_rel * n))
    else:
        d = 0 if float(n).is_integer() else 2
    s = format_number(n, d, group=False)
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return f"1:{s}"


def percent_text(d: float) -> str:
    """Signed percentage with 1 decimal: +100.0%."""
    s = format_number(d * 100.0, 1, group=False)
    return f"{s}%" if s.startswith("-") else f"+{s}%"


def calibration_text(cal: Calibration | None) -> str:
    """One line describing a scale, e.g. '1:250（图签，未验证）'."""
    if cal is None:
        return "未设定"
    if cal.method is Method.NOT_TO_SCALE:
        return "不按比例（NTS）"
    if cal.method is Method.NOMINAL:
        if cal.status is ScaleStatus.VERIFIED:
            return f"{scale_n_text(cal.nominal_n)}（已核对，相差 {percent_text(cal.check.deviation)}）"
        if cal.check is not None:
            return (
                f"{scale_n_text(cal.nominal_n)}（核对未通过：推算 "
                f"{scale_n_text(cal.check.derived_n, cal.check.u_check)}，相差 {percent_text(cal.check.deviation)}）"
            )
        return f"{scale_n_text(cal.nominal_n)}（名义，未验证）"
    # known distance
    ref = cal.reference
    known = format_number(ref.known_mm, 3 if not float(ref.known_mm).is_integer() else 0)
    s = f"{scale_n_text(cal.effective_n, cal.u_k)}（已知距离 {known} mm 校准）"
    return s


def derived_scale_message(cal: Calibration) -> str:
    """'推算比例 1:N（与图签标注相差 x%）' for known-distance / checked scales."""
    if cal.method is Method.KNOWN_DISTANCE:
        s = f"推算比例 {scale_n_text(cal.effective_n, cal.u_k)}"
        dev = cal.deviation_from_nominal
        if dev is not None:
            s += f"（与图签标注 {scale_n_text(cal.nominal_n)} 相差 {percent_text(dev)}）"
            u2 = COVERAGE_K * (cal.u_k or 0.0)
            if abs(dev) > max(u2, 0.005):
                s += "  ⚠ 与图签不符：可能是缩印/放大打印，或图签比例有误"
        return s
    if cal.check is not None:
        c = cal.check
        s = (
            f"推算比例 {scale_n_text(c.derived_n, c.u_check)}"
            f"（与图签标注 {scale_n_text(c.nominal_n)} 相差 {percent_text(c.deviation)}）"
        )
        s += "  ✔ 核对通过" if c.passed else "  ✘ 核对未通过：比例保持为“名义（未验证）”"
        return s
    return ""


def paper_size_text(width_mm: float, height_mm: float) -> str:
    """'841 × 594 mm（A1）' using the DISPLAYED orientation."""
    s = f"{format_number(width_mm, 1, group=False)} × {format_number(height_mm, 1, group=False)} mm"
    iso = nearest_iso_size(width_mm, height_mm)
    if iso is not None:
        s += f"（{iso[0]}）"
    return s


def tolerance_text(paper_expanded_mm: float, tolerance_mm: float) -> str:
    ok = paper_expanded_mm <= tolerance_mm
    u = format_number(math.ceil(paper_expanded_mm * 1000.0 - 1e-9) / 1000.0, 3, group=False)
    tol = format_number(tolerance_mm, 2, group=False)
    if ok:
        return f"图纸上误差 ±{u} mm ✔（要求 ≤ {tol} mm）"
    return f"图纸上误差 ±{u} mm ✘ 超过 {tol} mm：请放大后再点选"


@dataclass(frozen=True)
class ResultText:
    paper: str
    paper_dx: str
    paper_dy: str
    real: str
    real_dx: str
    real_dy: str
    scale: str
    status: str
    tolerance: str
    note: str  # reason why real length is not shown / warnings

    def as_dict(self) -> dict:
        return dict(self.__dict__)


def result_text(r: MeasurementResult, cal: Calibration | None, user_max: int | None = None) -> ResultText:
    real_note = ""
    if r.real is None:
        real = real_dx = real_dy = "—"
        real_note = r.real_blocked_reason
    else:
        real = quantity_text(r.real, "mm", user_max)
        real_dx = quantity_text(r.real_dx, "mm", user_max)
        real_dy = quantity_text(r.real_dy, "mm", user_max)
        if r.status is ScaleStatus.NOMINAL:
            real_note = "比例未验证：± 只含点选误差，不含比例误差"
    return ResultText(
        paper=quantity_text(r.paper, "mm", user_max),
        paper_dx=quantity_text(r.paper_dx, "mm", user_max),
        paper_dy=quantity_text(r.paper_dy, "mm", user_max),
        real=real,
        real_dx=real_dx,
        real_dy=real_dy,
        scale=calibration_text(cal),
        status=r.status.label_zh,
        tolerance=tolerance_text(r.paper_equiv_expanded_mm, r.tolerance_mm),
        note=real_note,
    )
