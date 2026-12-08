"""Units, display precision and paper-size helpers.

Internal values are float64; rounding happens only when formatting for display.
"""

from __future__ import annotations

import math
from enum import Enum

PT_PER_INCH = 72.0
MM_PER_INCH = 25.4
#: Paper millimetres per PDF point (1 pt = 1/72 inch).
PT_TO_MM = MM_PER_INCH / PT_PER_INCH
MM_TO_PT = PT_PER_INCH / MM_PER_INCH

#: 100 % zoom = 96 logical pixels per inch (same convention as Acrobat on Windows).
LOGICAL_DPI_AT_100 = 96.0


def px_per_pt(zoom: float) -> float:
    """Logical pixels per PDF point at a given zoom factor (1.0 == 100 %)."""
    return zoom * LOGICAL_DPI_AT_100 / PT_PER_INCH


def pt_to_mm(v_pt: float) -> float:
    return v_pt * PT_TO_MM


def mm_to_pt(v_mm: float) -> float:
    return v_mm * MM_TO_PT


class LengthUnit(Enum):
    MM = ("mm", 1.0)
    CM = ("cm", 10.0)
    M = ("m", 1000.0)
    INCH = ("in", 25.4)

    @property
    def symbol(self) -> str:
        return self.value[0]

    @property
    def mm_per_unit(self) -> float:
        return self.value[1]

    def from_mm(self, v_mm: float) -> float:
        return v_mm / self.mm_per_unit

    def to_mm(self, v: float) -> float:
        return v * self.mm_per_unit


# --------------------------------------------------------------------------- precision
def _leading_digit_and_exponent(u: float) -> tuple[int, int]:
    """Leading decimal digit and base-10 exponent of a positive float.

    Uses the shortest round-trip repr via scientific formatting, which avoids
    the classic ``int(0.3 / 0.1) == 2`` floating-point trap.
    """
    s = f"{u:.14e}"  # e.g. '3.00000000000000e-01'
    mantissa, exp = s.split("e")
    lead = int(mantissa[0])
    exponent = int(exp)
    if lead == 0:  # cannot happen for u > 0, defensive
        raise ValueError(f"unexpected mantissa for {u!r}")
    return lead, exponent


def uncertainty_sig_figs(u: float) -> int:
    """2 significant figures if the leading digit is 1 or 2, else 1 (GUM practice)."""
    lead, _ = _leading_digit_and_exponent(u)
    return 2 if lead < 3 else 1


def decimals_for_uncertainty(u: float) -> int:
    """Number of decimal places supported by an uncertainty ``u`` (> 0).

    May be negative (e.g. -1 means "round to tens").
    """
    if not (math.isfinite(u) and u > 0.0):
        raise ValueError(f"uncertainty must be finite and > 0, got {u!r}")
    sig = uncertainty_sig_figs(u)
    _, exponent = _leading_digit_and_exponent(u)
    return sig - 1 - exponent


def _scale_to_units(v: float, decimals: int) -> float:
    """v expressed in units of the last displayed digit (exact powers of ten)."""
    if decimals >= 0:
        return v * (10 ** decimals)
    return v / (10 ** (-decimals))


def _units_to_value(r: int, decimals: int) -> float:
    if decimals >= 0:
        return r / (10 ** decimals)
    return float(r * (10 ** (-decimals)))


def round_half_away(v: float, decimals: int) -> float:
    """Round half away from zero at ``decimals`` places (display only).

    A relative slack of 1e-9 treats values whose binary representation lies a
    hair below a decimal .5 (e.g. 2.675) as the decimal literal the user typed.
    """
    scaled = _scale_to_units(abs(v), decimals)
    r = math.floor(scaled + 0.5 + 1e-9 * max(1.0, scaled))
    return math.copysign(_units_to_value(r, decimals), v)


def round_up(v: float, decimals: int) -> float:
    """Round a non-negative uncertainty UP at ``decimals`` places (never understate)."""
    if v < 0:
        raise ValueError("round_up expects a non-negative value")
    scaled = _scale_to_units(v, decimals)
    r = math.ceil(scaled - 1e-9 * max(1.0, scaled))
    return _units_to_value(r, decimals)


def effective_decimals(u: float | None, user_max: int | None = None, fallback: int = 2) -> int:
    """Decimals to display: never more than the uncertainty supports.

    ``user_max`` can only reduce the count. When ``u`` is None (unknown),
    ``fallback`` is used (still capped by ``user_max``).
    """
    d = decimals_for_uncertainty(u) if u is not None else fallback
    if user_max is not None:
        d = min(d, user_max)
    return d


GROUP_SEP = " "  # narrow no-break space, SI style "8 700"


def format_number(v: float, decimals: int, group: bool = True) -> str:
    """Format ``v`` with ``decimals`` places (negative => round to tens, hundreds...)."""
    if decimals >= 0:
        r = round_half_away(v, decimals)
        s = f"{r:,.{decimals}f}" if group else f"{r:.{decimals}f}"
    else:
        r = round_half_away(v, decimals)
        s = f"{r:,.0f}" if group else f"{r:.0f}"
    if s.startswith("-") and float(s.replace(",", "")) == 0.0:
        s = s[1:]
    return s.replace(",", GROUP_SEP) if group else s


def format_with_uncertainty(
    v: float, u: float | None, user_max: int | None = None, fallback: int = 2
) -> tuple[str, str | None, int]:
    """Return (value_text, uncertainty_text_or_None, decimals)."""
    d = effective_decimals(u, user_max, fallback)
    vt = format_number(v, d)
    ut = None if u is None else format_number(round_up(u, d), d)
    return vt, ut, d


# --------------------------------------------------------------------------- ISO paper sizes
ISO_A_SIZES_MM: dict[str, tuple[float, float]] = {
    "A0": (841.0, 1189.0),
    "A1": (594.0, 841.0),
    "A2": (420.0, 594.0),
    "A3": (297.0, 420.0),
    "A4": (210.0, 297.0),
}


def nearest_iso_size(width_mm: float, height_mm: float, tolerance: float = 0.01):
    """Return (name, max_relative_deviation) if within ``tolerance``, else None.

    Orientation-independent. Used only as an informational hint (e.g. an A1
    drawing that arrives as an A3-sized page has probably been reduced).
    """
    short, long_ = sorted((width_mm, height_mm))
    best = None
    for name, (s, l) in ISO_A_SIZES_MM.items():
        dev = max(abs(short / s - 1.0), abs(long_ / l - 1.0))
        if best is None or dev < best[1]:
            best = (name, dev)
    if best is not None and best[1] <= tolerance:
        return best
    return None
