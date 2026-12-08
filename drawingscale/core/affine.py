"""2-D affine transforms in IEEE-754 binary64 (float64).

Convention (identical to PyMuPDF / PDF): points are ROW vectors.

            | a  b  0 |
    [x y 1] | c  d  0 |  =  [x' y' 1]      x' = a*x + c*y + e
            | e  f  1 |                     y' = b*x + d*y + f

``A.then(B)`` is the transform "apply A, then B", i.e. the matrix product A @ B.

All six coefficients are Python floats, which are IEEE-754 binary64 exactly like
``numpy.float64``. Scalar formulas are written out explicitly (instead of a 3x3
matmul) so results are deterministic and independent of BLAS/FMA choices; the
vectorised :meth:`Affine2D.apply_many` uses NumPy float64.

The inverse is computed in closed form, never via a general matrix inversion,
and :meth:`Affine2D.apply_inverse` subtracts the translation *before*
multiplying, which avoids cancellation error when translations are large
(e.g. far-panned views at high zoom).
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np


class SingularTransformError(ValueError):
    """Raised when a transform cannot be inverted."""


@dataclass(frozen=True, slots=True)
class Affine2D:
    a: float = 1.0
    b: float = 0.0
    c: float = 0.0
    d: float = 1.0
    e: float = 0.0
    f: float = 0.0

    def __post_init__(self) -> None:
        for name in ("a", "b", "c", "d", "e", "f"):
            v = getattr(self, name)
            fv = float(v)
            if not math.isfinite(fv):
                raise ValueError(f"Affine2D.{name} must be finite, got {v!r}")
            object.__setattr__(self, name, fv)

    # ------------------------------------------------------------------ factories
    @staticmethod
    def identity() -> "Affine2D":
        return Affine2D()

    @staticmethod
    def translation(tx: float, ty: float) -> "Affine2D":
        return Affine2D(1.0, 0.0, 0.0, 1.0, tx, ty)

    @staticmethod
    def scaling(sx: float, sy: float | None = None) -> "Affine2D":
        return Affine2D(sx, 0.0, 0.0, sx if sy is None else sy, 0.0, 0.0)

    @staticmethod
    def from_tuple(t) -> "Affine2D":
        a, b, c, d, e, f = (float(v) for v in t)
        return Affine2D(a, b, c, d, e, f)

    def to_tuple(self) -> tuple[float, float, float, float, float, float]:
        return (self.a, self.b, self.c, self.d, self.e, self.f)

    @property
    def matrix(self) -> np.ndarray:
        """3x3 float64 matrix (row-vector convention)."""
        return np.array(
            [[self.a, self.b, 0.0], [self.c, self.d, 0.0], [self.e, self.f, 1.0]],
            dtype=np.float64,
        )

    # ------------------------------------------------------------------ algebra
    @property
    def determinant(self) -> float:
        return self.a * self.d - self.b * self.c

    def then(self, other: "Affine2D") -> "Affine2D":
        """Return the transform that applies ``self`` first, then ``other``."""
        s, o = self, other
        return Affine2D(
            s.a * o.a + s.b * o.c,
            s.a * o.b + s.b * o.d,
            s.c * o.a + s.d * o.c,
            s.c * o.b + s.d * o.d,
            s.e * o.a + s.f * o.c + o.e,
            s.e * o.b + s.f * o.d + o.f,
        )

    def inverse(self) -> "Affine2D":
        det = self.determinant
        if det == 0.0 or not math.isfinite(det):
            raise SingularTransformError(f"transform is singular (det={det!r})")
        ia = self.d / det
        ib = -self.b / det
        ic = -self.c / det
        id_ = self.a / det
        ie = -(self.e * ia + self.f * ic)
        if_ = -(self.e * ib + self.f * id_)
        return Affine2D(ia, ib, ic, id_, ie, if_)

    # ------------------------------------------------------------------ application
    def apply(self, x: float, y: float) -> tuple[float, float]:
        return (self.a * x + self.c * y + self.e, self.b * x + self.d * y + self.f)

    def apply_vector(self, dx: float, dy: float) -> tuple[float, float]:
        """Apply only the linear part (for difference vectors)."""
        return (self.a * dx + self.c * dy, self.b * dx + self.d * dy)

    def apply_inverse(self, x: float, y: float) -> tuple[float, float]:
        """Map a point back through the inverse, without forming the inverse matrix.

        Translation is removed first, then the 2x2 part is inverted in closed form.
        """
        det = self.determinant
        if det == 0.0 or not math.isfinite(det):
            raise SingularTransformError(f"transform is singular (det={det!r})")
        u = x - self.e
        v = y - self.f
        return ((u * self.d - v * self.c) / det, (v * self.a - u * self.b) / det)

    def apply_many(self, pts) -> np.ndarray:
        """Vectorised apply for an (N, 2) array-like; returns float64 (N, 2)."""
        p = np.asarray(pts, dtype=np.float64).reshape(-1, 2)
        out = np.empty_like(p)
        out[:, 0] = self.a * p[:, 0] + self.c * p[:, 1] + self.e
        out[:, 1] = self.b * p[:, 0] + self.d * p[:, 1] + self.f
        return out

    def is_axis_aligned(self) -> bool:
        """True if the linear part maps axes onto axes (0/90/180/270 + scale)."""
        return (self.b == 0.0 and self.c == 0.0) or (self.a == 0.0 and self.d == 0.0)


VALID_ROTATIONS = (0, 90, 180, 270)


def normalize_rotation(rotation: int) -> int:
    r = int(rotation) % 360
    if r not in VALID_ROTATIONS:
        raise ValueError(f"page rotation must be a multiple of 90, got {rotation!r}")
    return r


def page_rotation(rotation: int, width: float, height: float) -> Affine2D:
    """Map UNROTATED page space -> ROTATED (as displayed) page space.

    ``width``/``height`` are the unrotated page size in pt (origin top-left,
    y down). The matrices reproduce MuPDF's ``JM_rotate_page_matrix`` (clockwise
    display rotation), but are built from float64 page sizes. Coefficients are
    exactly 0/±1, so the linear part introduces no rounding.
    """
    r = normalize_rotation(rotation)
    w = float(width)
    h = float(height)
    if r == 0:
        return Affine2D()
    if r == 90:
        return Affine2D(0.0, 1.0, -1.0, 0.0, h, 0.0)
    if r == 180:
        return Affine2D(-1.0, 0.0, 0.0, -1.0, w, h)
    return Affine2D(0.0, -1.0, 1.0, 0.0, 0.0, w)  # 270


def rotated_size(rotation: int, width: float, height: float) -> tuple[float, float]:
    r = normalize_rotation(rotation)
    return (height, width) if r in (90, 270) else (width, height)
