"""Core data structures. Only page coordinates are ever stored.

Page space ("page coordinates"): the UNROTATED page, origin at the CropBox
top-left corner, x to the right, y DOWN, unit = PDF point (1/72 inch) with
/UserUnit already applied. This is the space PyMuPDF uses for get_drawings().
"""

from __future__ import annotations

import hashlib
import json
import math
import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone

from .affine import normalize_rotation


def new_id() -> str:
    return uuid.uuid4().hex


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


@dataclass(frozen=True, slots=True)
class PagePoint:
    """A picked point in page space plus its 1-sigma pointing uncertainty (pt, per axis)."""

    x: float
    y: float
    sigma: float = 0.0

    def __post_init__(self) -> None:
        for name in ("x", "y", "sigma"):
            v = float(getattr(self, name))
            if not math.isfinite(v):
                raise ValueError(f"PagePoint.{name} must be finite")
            object.__setattr__(self, name, v)
        if self.sigma < 0:
            raise ValueError("sigma must be >= 0")

    def to_dict(self) -> dict:
        return {"x": self.x, "y": self.y, "sigma": self.sigma}

    @staticmethod
    def from_dict(d: dict) -> "PagePoint":
        return PagePoint(float(d["x"]), float(d["y"]), float(d.get("sigma", 0.0)))


def distance_pt(a: PagePoint, b: PagePoint) -> float:
    return math.hypot(b.x - a.x, b.y - a.y)


@dataclass(frozen=True, slots=True)
class RectPt:
    """Axis-aligned rectangle in page space (normalised so x0<=x1, y0<=y1)."""

    x0: float
    y0: float
    x1: float
    y1: float

    def __post_init__(self) -> None:
        x0, x1 = sorted((float(self.x0), float(self.x1)))
        y0, y1 = sorted((float(self.y0), float(self.y1)))
        for v in (x0, y0, x1, y1):
            if not math.isfinite(v):
                raise ValueError("RectPt coordinates must be finite")
        object.__setattr__(self, "x0", x0)
        object.__setattr__(self, "y0", y0)
        object.__setattr__(self, "x1", x1)
        object.__setattr__(self, "y1", y1)

    @property
    def width(self) -> float:
        return self.x1 - self.x0

    @property
    def height(self) -> float:
        return self.y1 - self.y0

    @property
    def area(self) -> float:
        return self.width * self.height

    def contains(self, x: float, y: float) -> bool:
        return self.x0 <= x <= self.x1 and self.y0 <= y <= self.y1

    def to_list(self) -> list[float]:
        return [self.x0, self.y0, self.x1, self.y1]

    @staticmethod
    def from_list(v) -> "RectPt":
        return RectPt(*(float(t) for t in v))


@dataclass(frozen=True, slots=True)
class PageGeometry:
    """Geometry that a calibration depends on. Any change => calibration invalid.

    ``width``/``height``: unrotated page size in pt (UserUnit applied).
    ``rotation``: /Rotate (0/90/180/270).
    ``boxes``: canonical description of the raw page boxes (MediaBox, CropBox,
    UserUnit as read from the file) so that changes are detected even when
    the derived size happens to be equal.
    """

    width: float
    height: float
    rotation: int
    boxes: str = ""

    def __post_init__(self) -> None:
        object.__setattr__(self, "width", float(self.width))
        object.__setattr__(self, "height", float(self.height))
        object.__setattr__(self, "rotation", normalize_rotation(self.rotation))

    def to_dict(self) -> dict:
        return asdict(self)

    @staticmethod
    def from_dict(d: dict) -> "PageGeometry":
        return PageGeometry(d["width"], d["height"], d["rotation"], d.get("boxes", ""))

    def signature(self) -> str:
        """Stable string; floats via repr (exact round-trip)."""
        return json.dumps(
            [repr(self.width), repr(self.height), self.rotation, self.boxes],
            separators=(",", ":"),
        )


@dataclass(frozen=True, slots=True)
class PageKey:
    """Identifies exactly one page of exactly one file version."""

    doc_sha256: str
    page_index: int
    geometry: PageGeometry

    def to_dict(self) -> dict:
        return {
            "doc_sha256": self.doc_sha256,
            "page_index": self.page_index,
            "geometry": self.geometry.to_dict(),
        }

    @staticmethod
    def from_dict(d: dict) -> "PageKey":
        return PageKey(d["doc_sha256"], int(d["page_index"]), PageGeometry.from_dict(d["geometry"]))

    def digest(self) -> str:
        s = f"{self.doc_sha256}|{self.page_index}|{self.geometry.signature()}"
        return hashlib.sha256(s.encode("utf-8")).hexdigest()


@dataclass(frozen=True, slots=True)
class Measurement:
    """A stored A->B measurement: page coordinates + which calibration was used.

    Real lengths are NOT stored; they are recomputed from these immutable inputs
    (calibrations are immutable too), so the result can never drift.
    """

    id: str
    page: PageKey
    a: PagePoint
    b: PagePoint
    zone_id: str | None  # region id, or None for the page-level scale
    calibration_id: str | None
    created_at: str = field(default_factory=utc_now_iso)
    note: str = ""
    blocked_reason: str = ""  # why no real length was given
    blocked_status: str = ""  # ScaleStatus value when blocked without a calibration (e.g. "invalid")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "page": self.page.to_dict(),
            "a": self.a.to_dict(),
            "b": self.b.to_dict(),
            "zone_id": self.zone_id,
            "calibration_id": self.calibration_id,
            "created_at": self.created_at,
            "note": self.note,
            "blocked_reason": self.blocked_reason,
            "blocked_status": self.blocked_status,
        }

    @staticmethod
    def from_dict(d: dict) -> "Measurement":
        return Measurement(
            id=d["id"],
            page=PageKey.from_dict(d["page"]),
            a=PagePoint.from_dict(d["a"]),
            b=PagePoint.from_dict(d["b"]),
            zone_id=d.get("zone_id"),
            calibration_id=d.get("calibration_id"),
            created_at=d.get("created_at", ""),
            note=d.get("note", ""),
            blocked_reason=d.get("blocked_reason", ""),
            blocked_status=d.get("blocked_status", ""),
        )
