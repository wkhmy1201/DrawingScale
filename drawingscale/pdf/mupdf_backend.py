"""PyMuPDF implementation of PdfBackend.

Facts verified by tests/pdf/test_mupdf_pitfalls.py (PyMuPDF 2.2 / MuPDF 1.28.6):

1. /UserUnit is applied to page.rect, get_drawings() and rendering, but NOT to
   page.mediabox / page.cropbox. -> sizes come from page.rect only.
2. Page boxes and Matrix inversion are float32 precision. -> we never invert
   PyMuPDF matrices; all math is float64 in core/.
3. Page coordinates are relative to the CropBox top-left.
4. get_drawings() returns UNROTATED page coordinates.
5. page.rotation_matrix / derotation_matrix IGNORE /UserUnit (translation is
   10x too small on a /UserUnit 10 page with /Rotate != 0). -> R is built in
   float64 by core.affine.page_rotation from page.rect, never taken from PyMuPDF.
6. page.rect is the ROTATED rectangle. -> the unrotated size is obtained by
   swapping width/height for 90/270 (not via derotation_matrix, see 5).

PyMuPDF is not thread-safe: open one MupdfDocument per thread.
"""

from __future__ import annotations

from pathlib import Path

import pymupdf

from drawingscale.core.affine import normalize_rotation

from .backend import PageInfo, PdfBackend, PdfDocument, RenderedImage, file_sha256


def _num(v: str) -> float:
    return float(v)


def _raw_box(doc: pymupdf.Document, xref: int, key: str, fallback) -> tuple[float, float, float, float]:
    """Read a page box exactly as written in the file (inherits via Parent if absent)."""
    t, v = doc.xref_get_key(xref, key)
    if t == "array":
        parts = v.strip("[]").split()
        if len(parts) == 4:
            try:
                return tuple(_num(p) for p in parts)  # type: ignore[return-value]
            except ValueError:
                pass
    return tuple(float(x) for x in fallback)  # type: ignore[return-value]


class MupdfDocument(PdfDocument):
    def __init__(self, path: str | Path, compute_hash: bool = True) -> None:
        self.path = Path(path)
        self.sha256 = file_sha256(self.path) if compute_hash else ""
        self._doc = pymupdf.open(self.path)
        self._dl: dict[int, pymupdf.DisplayList] = {}
        self._info: dict[int, PageInfo] = {}

    @property
    def page_count(self) -> int:
        return self._doc.page_count

    def page_info(self, index: int) -> PageInfo:
        if index in self._info:
            return self._info[index]
        page = self._doc[index]
        rot = normalize_rotation(page.rotation)
        rect = page.rect  # rotated, UserUnit applied (float32 values)
        rw = rect.x1 - rect.x0
        rh = rect.y1 - rect.y0
        w, h = (rh, rw) if rot in (90, 270) else (rw, rh)
        t, uu = self._doc.xref_get_key(page.xref, "UserUnit")
        user_unit = float(uu) if t in ("int", "real") else 1.0
        info = PageInfo(
            index=index,
            width=float(w),
            height=float(h),
            rotation=rot,
            user_unit=user_unit,
            mediabox_raw=_raw_box(self._doc, page.xref, "MediaBox", page.mediabox),
            cropbox_raw=_raw_box(self._doc, page.xref, "CropBox", page.cropbox),
            label=page.get_label() or "",
        )
        self._info[index] = info
        return info

    def _display_list(self, index: int) -> pymupdf.DisplayList:
        dl = self._dl.get(index)
        if dl is None:
            dl = self._doc[index].get_displaylist()
            self._dl[index] = dl
        return dl

    def render(self, index: int, scale: float, clip) -> RenderedImage:
        x0, y0, x1, y1 = clip
        pix = self._display_list(index).get_pixmap(
            matrix=pymupdf.Matrix(scale, 0, 0, scale, 0, 0),
            colorspace=pymupdf.csRGB,
            alpha=False,
            clip=pymupdf.Rect(x0, y0, x1, y1),
        )
        return RenderedImage(
            samples=bytes(pix.samples),
            width=pix.width,
            height=pix.height,
            stride=pix.stride,
            x0=pix.x,
            y0=pix.y,
            scale=float(scale),
        )

    def line_segments(self, index: int):
        segs = []
        for path in self._doc[index].get_drawings():
            for item in path["items"]:
                if item[0] == "l":
                    p, q = item[1], item[2]
                    segs.append((float(p.x), float(p.y), float(q.x), float(q.y)))
        return segs

    def text_lines(self, index: int):
        """Words grouped into lines. Verified: get_text() coordinates are in the
        same page space as get_drawings() (unrotated, CropBox origin, UserUnit applied)."""
        groups: dict[tuple[int, int], list] = {}
        for x0, y0, x1, y1, word, block, line, _wno in self._doc[index].get_text("words"):
            groups.setdefault((block, line), []).append((x0, y0, x1, y1, word))
        out = []
        for key in sorted(groups):
            ws = groups[key]
            bbox = (
                float(min(w[0] for w in ws)),
                float(min(w[1] for w in ws)),
                float(max(w[2] for w in ws)),
                float(max(w[3] for w in ws)),
            )
            out.append((bbox, " ".join(w[4] for w in ws)))
        return out

    def close(self) -> None:
        self._dl.clear()
        self._doc.close()


class MupdfBackend(PdfBackend):
    name = "PyMuPDF"
    version = f"{pymupdf.__version__} (MuPDF {pymupdf.mupdf_version})"

    def open(self, path: str | Path, compute_hash: bool = True) -> MupdfDocument:
        return MupdfDocument(path, compute_hash=compute_hash)
