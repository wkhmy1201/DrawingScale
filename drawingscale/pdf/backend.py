"""PdfBackend interface.

PyMuPDF is AGPL-3.0; keeping all PDF access behind this interface lets the
library be replaced (e.g. by pypdfium2) without touching measurement code.

Coordinate contract for every implementation
--------------------------------------------
* Page coordinates: UNROTATED page, origin at the CropBox top-left corner,
  x right, y down, unit pt, /UserUnit applied (see core/model.py).
* ``PageInfo.width``/``height`` are the unrotated size in those units.
* ``render`` works in ROTATED page space scaled by ``scale`` (device pixels per
  pt): device = (page . R) * scale, where R = core.affine.page_rotation(...).
  The returned image's top-left pixel covers device pixels
  [x0, x0+1) x [y0, y0+1); implementations must report the true integer origin
  they rendered (which may differ from the requested clip by rounding).
"""

from __future__ import annotations

import hashlib
from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path

from drawingscale.core.model import PageGeometry


@dataclass(frozen=True, slots=True)
class PageInfo:
    index: int
    width: float  # unrotated, pt, UserUnit applied
    height: float
    rotation: int  # 0/90/180/270
    user_unit: float
    mediabox_raw: tuple[float, float, float, float]  # as stored in the file (user units)
    cropbox_raw: tuple[float, float, float, float]
    label: str = ""

    @property
    def geometry(self) -> PageGeometry:
        boxes = "MB=" + ",".join(repr(v) for v in self.mediabox_raw)
        boxes += ";CB=" + ",".join(repr(v) for v in self.cropbox_raw)
        boxes += f";UU={self.user_unit!r}"
        return PageGeometry(self.width, self.height, self.rotation, boxes)


@dataclass(frozen=True, slots=True)
class RenderedImage:
    """RGB888 image covering device pixels [x0, x0+width) x [y0, y0+height)."""

    samples: bytes
    width: int
    height: int
    stride: int
    x0: int
    y0: int
    scale: float  # device px per pt


class PdfDocument(ABC):
    path: Path
    sha256: str

    @property
    @abstractmethod
    def page_count(self) -> int: ...

    @abstractmethod
    def page_info(self, index: int) -> PageInfo: ...

    @abstractmethod
    def render(
        self, index: int, scale: float, clip: tuple[float, float, float, float]
    ) -> RenderedImage:
        """Render the part of the ROTATED page inside ``clip`` (rotated-page pt)."""

    @abstractmethod
    def line_segments(self, index: int) -> list[tuple[float, float, float, float]]:
        """Straight vector segments in page coordinates (for future snapping)."""

    def text_lines(self, index: int) -> list[tuple[tuple[float, float, float, float], str]]:
        """Text lines as ((x0, y0, x1, y1) in page coordinates, text). Optional."""
        return []

    @abstractmethod
    def close(self) -> None: ...


class PdfBackend(ABC):
    name: str
    version: str

    @abstractmethod
    def open(self, path: str | Path, compute_hash: bool = True) -> PdfDocument:
        """Open a document. ``compute_hash=False`` skips SHA-256 (render workers)."""


def file_sha256(path: str | Path, chunk: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            b = f.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()
