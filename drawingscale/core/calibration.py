"""Scales, known-distance calibration, nominal-scale checks and scale regions.

Symbols (see docs/MATH.md):
    k      real millimetres per page point (mm/pt)
    N      scale denominator, 1:N  ->  k = N * PT_TO_MM
    u_k    RELATIVE standard (1-sigma) uncertainty of k; None = unknown/unverified

Calibrations are immutable value objects. Changing a scale creates a NEW
calibration (new id), so stored measurements keep pointing at the exact scale
they were computed with.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field, replace
from enum import Enum

from .model import PagePoint, RectPt, distance_pt, new_id, utc_now_iso
from .units import PT_TO_MM

#: Coverage factor for displayed (expanded) uncertainty U = K * sigma (~95 %).
COVERAGE_K = 2.0

#: Preset scale denominators offered in the UI.
PRESET_SCALES: tuple[int, ...] = (1, 5, 10, 20, 25, 50, 75, 100, 150, 200, 250, 300, 500, 1000)


class ScaleStatus(str, Enum):
    UNSET = "unset"  # no scale set: real length NOT shown
    NOT_TO_SCALE = "nts"  # NOT TO SCALE: real length NOT shown
    NOMINAL = "nominal"  # standard scale chosen, not verified: shown, flagged
    VERIFIED = "verified"  # calibrated or checked: shown with +/- U
    INVALID = "invalid"  # file/page geometry changed: blocked until re-confirmed

    @property
    def label_zh(self) -> str:
        return {
            "unset": "未设定",
            "nts": "不按比例",
            "nominal": "名义（未验证）",
            "verified": "已验证",
            "invalid": "失效",
        }[self.value]

    @property
    def shows_real_length(self) -> bool:
        return self in (ScaleStatus.NOMINAL, ScaleStatus.VERIFIED)


class Method(str, Enum):
    NOT_TO_SCALE = "nts"
    NOMINAL = "nominal"
    KNOWN_DISTANCE = "known_distance"


def nominal_k(n: float) -> float:
    """k (mm/pt) for a 1:N scale."""
    n = float(n)
    if not (math.isfinite(n) and n > 0):
        raise ValueError(f"scale denominator must be > 0, got {n!r}")
    return n * PT_TO_MM


def k_to_n(k: float) -> float:
    return k / PT_TO_MM


# --------------------------------------------------------------------------- reference line
@dataclass(frozen=True, slots=True)
class ReferenceLine:
    """Two picked points whose true distance is known (e.g. grid 113 100 mm)."""

    p1: PagePoint
    p2: PagePoint
    known_mm: float
    sigma_known_mm: float = 0.0

    def __post_init__(self) -> None:
        km = float(self.known_mm)
        sk = float(self.sigma_known_mm)
        if not (math.isfinite(km) and km > 0):
            raise ValueError("known length must be > 0")
        if not (math.isfinite(sk) and sk >= 0):
            raise ValueError("sigma of known length must be >= 0")
        object.__setattr__(self, "known_mm", km)
        object.__setattr__(self, "sigma_known_mm", sk)
        if self.length_pt <= 0.0:
            raise ValueError("reference points coincide")

    @property
    def length_pt(self) -> float:
        return distance_pt(self.p1, self.p2)

    @property
    def k(self) -> float:
        """Real mm per page pt implied by this line: k = L_known / l_cal."""
        return self.known_mm / self.length_pt

    @property
    def u_k(self) -> float:
        """Relative 1-sigma uncertainty of k.

        u_k = sqrt( (s1^2 + s2^2) / l_cal^2 + (s_known / L_known)^2 )
        (the task book's 2*s_p^2 term, generalised to per-point sigmas).
        """
        l = self.length_pt
        return math.sqrt(
            (self.p1.sigma ** 2 + self.p2.sigma ** 2) / (l * l)
            + (self.sigma_known_mm / self.known_mm) ** 2
        )

    @property
    def derived_n(self) -> float:
        return k_to_n(self.k)

    def to_dict(self) -> dict:
        return {
            "p1": self.p1.to_dict(),
            "p2": self.p2.to_dict(),
            "known_mm": self.known_mm,
            "sigma_known_mm": self.sigma_known_mm,
        }

    @staticmethod
    def from_dict(d: dict) -> "ReferenceLine":
        return ReferenceLine(
            PagePoint.from_dict(d["p1"]),
            PagePoint.from_dict(d["p2"]),
            float(d["known_mm"]),
            float(d.get("sigma_known_mm", 0.0)),
        )


@dataclass(frozen=True, slots=True)
class NominalCheck:
    """Result of checking a title-block scale 1:N against a known distance.

    deviation d = N_derived / N_nominal - 1   (e.g. +1.0 == +100 %).
    Passes when |d| <= COVERAGE_K * u_check.
    """

    nominal_n: float
    reference: ReferenceLine
    derived_n: float
    deviation: float
    u_check: float
    passed: bool

    def to_dict(self) -> dict:
        return {
            "nominal_n": self.nominal_n,
            "reference": self.reference.to_dict(),
            "derived_n": self.derived_n,
            "deviation": self.deviation,
            "u_check": self.u_check,
            "passed": self.passed,
        }

    @staticmethod
    def from_dict(d: dict) -> "NominalCheck":
        return NominalCheck(
            float(d["nominal_n"]),
            ReferenceLine.from_dict(d["reference"]),
            float(d["derived_n"]),
            float(d["deviation"]),
            float(d["u_check"]),
            bool(d["passed"]),
        )


def check_nominal(nominal_n: float, ref: ReferenceLine) -> NominalCheck:
    k_nom = nominal_k(nominal_n)
    d = ref.k / k_nom - 1.0
    u = ref.u_k
    return NominalCheck(
        nominal_n=float(nominal_n),
        reference=ref,
        derived_n=ref.derived_n,
        deviation=d,
        u_check=u,
        passed=abs(d) <= COVERAGE_K * u,
    )


# --------------------------------------------------------------------------- calibration
@dataclass(frozen=True, slots=True)
class Calibration:
    id: str
    method: Method
    nominal_n: float | None = None  # title-block scale, if known
    k_mm_per_pt: float | None = None  # None for NOT TO SCALE
    u_k: float | None = None  # relative 1-sigma; None = unverified
    reference: ReferenceLine | None = None  # known-distance line (KNOWN_DISTANCE)
    check: NominalCheck | None = None  # last nominal check (NOMINAL)
    created_at: str = field(default_factory=utc_now_iso)
    note: str = ""
    supersedes: str | None = None  # id of the calibration this one replaced

    @property
    def status(self) -> ScaleStatus:
        if self.method is Method.NOT_TO_SCALE:
            return ScaleStatus.NOT_TO_SCALE
        if self.method is Method.KNOWN_DISTANCE:
            return ScaleStatus.VERIFIED
        if self.check is not None and self.check.passed:
            return ScaleStatus.VERIFIED
        return ScaleStatus.NOMINAL

    @property
    def effective_n(self) -> float | None:
        """The 1:N actually used for real lengths (derived for KNOWN_DISTANCE)."""
        return None if self.k_mm_per_pt is None else k_to_n(self.k_mm_per_pt)

    @property
    def deviation_from_nominal(self) -> float | None:
        """N_used / N_nominal - 1 for calibrated scales with a known title-block scale."""
        if self.method is Method.KNOWN_DISTANCE and self.nominal_n and self.k_mm_per_pt:
            return self.effective_n / self.nominal_n - 1.0
        if self.check is not None:
            return self.check.deviation
        return None

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "method": self.method.value,
            "nominal_n": self.nominal_n,
            "k_mm_per_pt": self.k_mm_per_pt,
            "u_k": self.u_k,
            "reference": None if self.reference is None else self.reference.to_dict(),
            "check": None if self.check is None else self.check.to_dict(),
            "created_at": self.created_at,
            "note": self.note,
            "supersedes": self.supersedes,
        }

    @staticmethod
    def from_dict(d: dict) -> "Calibration":
        return Calibration(
            id=d["id"],
            method=Method(d["method"]),
            nominal_n=d.get("nominal_n"),
            k_mm_per_pt=d.get("k_mm_per_pt"),
            u_k=d.get("u_k"),
            reference=None if d.get("reference") is None else ReferenceLine.from_dict(d["reference"]),
            check=None if d.get("check") is None else NominalCheck.from_dict(d["check"]),
            created_at=d.get("created_at", ""),
            note=d.get("note", ""),
            supersedes=d.get("supersedes"),
        )


def make_not_to_scale(note: str = "", supersedes: str | None = None) -> Calibration:
    return Calibration(id=new_id(), method=Method.NOT_TO_SCALE, note=note, supersedes=supersedes)


def make_nominal(n: float, note: str = "", supersedes: str | None = None) -> Calibration:
    return Calibration(
        id=new_id(),
        method=Method.NOMINAL,
        nominal_n=float(n),
        k_mm_per_pt=nominal_k(n),
        u_k=None,
        note=note,
        supersedes=supersedes,
    )


def make_known_distance(
    ref: ReferenceLine, nominal_n: float | None = None, note: str = "", supersedes: str | None = None
) -> Calibration:
    return Calibration(
        id=new_id(),
        method=Method.KNOWN_DISTANCE,
        nominal_n=None if nominal_n is None else float(nominal_n),
        k_mm_per_pt=ref.k,
        u_k=ref.u_k,
        reference=ref,
        note=note,
        supersedes=supersedes,
    )


def verify_nominal(cal: Calibration, ref: ReferenceLine) -> Calibration:
    """Check a NOMINAL calibration against a known distance; return a NEW calibration.

    k is NOT changed. If the check passes, the new calibration is VERIFIED with
    u_k = sqrt(u_check^2 + d^2) (the observed deviation is folded in). If it fails
    the new calibration stays NOMINAL (u_k None) and records the failed check.
    """
    if cal.method is not Method.NOMINAL or cal.nominal_n is None:
        raise ValueError("only a nominal (standard) scale can be checked")
    chk = check_nominal(cal.nominal_n, ref)
    u_k = math.hypot(chk.u_check, chk.deviation) if chk.passed else None
    return replace(
        cal,
        id=new_id(),
        u_k=u_k,
        check=chk,
        created_at=utc_now_iso(),
        supersedes=cal.id,
    )


# --------------------------------------------------------------------------- regions
@dataclass(frozen=True, slots=True)
class Region:
    """A rectangle on a page with its own scale (e.g. a 1:300 site plan inset)."""

    id: str
    rect: RectPt
    label: str = ""
    created_at: str = field(default_factory=utc_now_iso)

    def to_dict(self) -> dict:
        return {"id": self.id, "rect": self.rect.to_list(), "label": self.label, "created_at": self.created_at}

    @staticmethod
    def from_dict(d: dict) -> "Region":
        return Region(d["id"], RectPt.from_list(d["rect"]), d.get("label", ""), d.get("created_at", ""))


def zone_of(regions, x: float, y: float) -> Region | None:
    """Innermost (smallest-area) region containing the point; None = page level.

    Ties are broken by most recently created, then by id, so the result is
    deterministic.
    """
    hits = [r for r in regions if r.rect.contains(x, y)]
    if not hits:
        return None
    hits.sort(key=lambda r: (r.rect.area, _neg_str(r.created_at), r.id))
    return hits[0]


def _neg_str(s: str) -> tuple:
    # sort helper: later ISO timestamps first
    return tuple(-ord(ch) for ch in s)


@dataclass(frozen=True, slots=True)
class ZoneResolution:
    ok: bool
    region: Region | None  # None = page-level scale
    reason: str = ""


def resolve_zone(regions, a: PagePoint, b: PagePoint) -> ZoneResolution:
    """Both points must lie in the SAME zone (same region, or both outside all regions)."""
    za = zone_of(regions, a.x, a.y)
    zb = zone_of(regions, b.x, b.y)
    ida = None if za is None else za.id
    idb = None if zb is None else zb.id
    if ida != idb:
        return ZoneResolution(False, None, "A、B 不在同一比例区域，不能计算真实长度")
    return ZoneResolution(True, za)
