"""Generate reference PDFs with exactly known geometry, plus JSON ground truth.

Independent of PyMuPDF: the PDF bytes are written by hand here, so the truth
comes from the PDF specification, not from the library under test.

Ground truth (page coordinates, as DrawingScale defines them):
    x_page = (x_user - CropBox.x0) * UserUnit
    y_page = (CropBox.y1 - y_user) * UserUnit
i.e. UNROTATED page, origin at the CropBox top-left, y down, unit pt.

Drawing coordinates are quantised to multiples of 1/1024 user unit, which are
exactly representable both as short decimals and as float32, so MuPDF parses
them without rounding. "real_mm" in the truth is computed from the coordinates
as written (the file is the truth); "nominal_real_mm" is the design intent.

Usage:  python -m tests.make_reference [OUTDIR]
"""

from __future__ import annotations

import json
import math
import sys
from dataclasses import dataclass, field
from pathlib import Path

GENERATOR_VERSION = 1
PT_PER_MM = 72.0 / 25.4
MM_PER_PT = 25.4 / 72.0

PAPER_MM = {
    "A4": (210.0, 297.0),
    "A3": (297.0, 420.0),
    "A2": (420.0, 594.0),
    "A1": (594.0, 841.0),
    "A0": (841.0, 1189.0),
}

DEFAULT_OUT = Path(__file__).resolve().parent / "reference" / "generated"


def q(v: float) -> float:
    """Quantise to 1/1024 (exact in float32 for |v| < 16384, exact short decimal)."""
    return round(v * 1024.0) / 1024.0


def num(v: float) -> str:
    v = float(v)
    if v == 0:
        return "0"
    r = repr(v)
    if "e" in r or "E" in r:
        r = f"{v:.12f}".rstrip("0").rstrip(".")
    if r.endswith(".0"):
        r = r[:-2]
    return r


# =============================================================================== PDF writer
class PdfWriter:
    """Minimal PDF 1.7 writer: one Pages tree, Helvetica, uncompressed streams."""

    def __init__(self) -> None:
        self.objects: list[bytes | None] = [None, None, None]  # 1 catalog, 2 pages, 3 font
        self.page_ids: list[int] = []
        self.objects[2] = b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>"

    def _add(self, data: bytes) -> int:
        self.objects.append(data)
        return len(self.objects)

    def add_page(self, mediabox, cropbox, rotate: int, user_unit: float, content: str) -> None:
        stream = content.encode("latin-1")
        cid = self._add(b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"\nendstream")
        parts = [
            "/Type /Page /Parent 2 0 R",
            "/MediaBox [" + " ".join(num(v) for v in mediabox) + "]",
            "/CropBox [" + " ".join(num(v) for v in cropbox) + "]",
            f"/Rotate {rotate}",
            f"/Contents {cid} 0 R",
            "/Resources << /Font << /F1 3 0 R >> >>",
        ]
        if user_unit != 1.0:
            parts.append(f"/UserUnit {num(user_unit)}")
        pid = self._add(("<< " + " ".join(parts) + " >>").encode("latin-1"))
        self.page_ids.append(pid)

    def save(self, path: Path) -> None:
        kids = " ".join(f"{p} 0 R" for p in self.page_ids)
        self.objects[0] = b"<< /Type /Catalog /Pages 2 0 R >>"
        self.objects[1] = f"<< /Type /Pages /Kids [{kids}] /Count {len(self.page_ids)} >>".encode()
        out = bytearray(b"%PDF-1.7\n%\xe2\xe3\xcf\xd3\n")
        offsets = []
        for i, obj in enumerate(self.objects, start=1):
            offsets.append(len(out))
            out += b"%d 0 obj\n" % i + obj + b"\nendobj\n"
        xref = len(out)
        out += b"xref\n0 %d\n" % (len(self.objects) + 1)
        out += b"0000000000 65535 f \n"
        for off in offsets:
            out += b"%010d 00000 n \n" % off
        out += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(self.objects) + 1, xref)
        path.write_bytes(bytes(out))


class Canvas:
    """Content-stream builder in PDF user space (y up)."""

    def __init__(self) -> None:
        self.ops: list[str] = []

    def line(self, x1, y1, x2, y2, width) -> None:
        self.ops.append(
            f"{num(width)} w 0 J 0 0 0 RG {num(x1)} {num(y1)} m {num(x2)} {num(y2)} l S"
        )

    def cross(self, x, y, half, width) -> None:
        self.ops.append(
            f"{num(width)} w 0 J 0 0 1 RG {num(x - half)} {num(y)} m {num(x + half)} {num(y)} l "
            f"{num(x)} {num(y - half)} m {num(x)} {num(y + half)} l S"
        )

    def rect(self, x0, y0, x1, y1, width, gray=0.6) -> None:
        self.ops.append(
            f"{num(width)} w {num(gray)} G {num(x0)} {num(y0)} {num(x1 - x0)} {num(y1 - y0)} re S"
        )

    def text(self, x, y, size, s: str) -> None:
        s = s.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
        self.ops.append(f"BT 0 g /F1 {num(size)} Tf {num(x)} {num(y)} Td ({s}) Tj ET")

    def push(self, a, b, c, d, e, f) -> None:
        self.ops.append(f"q {num(a)} {num(b)} {num(c)} {num(d)} {num(e)} {num(f)} cm")

    def pop(self) -> None:
        self.ops.append("Q")

    def content(self) -> str:
        return "\n".join(self.ops) + "\n"


# =============================================================================== page model
@dataclass
class PageSpec:
    name: str
    paper: str
    landscape: bool
    rotation: int = 0
    user_unit: float = 1.0
    crop_offset: bool = False
    print_factor: float = 1.0  # content (and page) reduced by this factor
    scale_n: float | None = None  # page-level drawing scale, if any
    canvas: Canvas = field(default_factory=Canvas)
    lines: list = field(default_factory=list)
    marks: list = field(default_factory=list)
    regions: list = field(default_factory=list)
    extra: dict = field(default_factory=dict)

    # ---- geometry (user units) ----
    def __post_init__(self) -> None:
        w_mm, h_mm = PAPER_MM[self.paper]
        if self.landscape:
            w_mm, h_mm = h_mm, w_mm
        self.drawing_w_mm = w_mm  # unreduced drawing size
        self.drawing_h_mm = h_mm
        f = self.print_factor
        uu = self.user_unit
        self.w_user = q(w_mm * f * PT_PER_MM / uu)
        self.h_user = q(h_mm * f * PT_PER_MM / uu)
        if self.crop_offset:
            m = q(30.0 / uu)
            self.mediabox = [0.0, 0.0, q(self.w_user + 3 * m), q(self.h_user + 2.5 * m)]
            x0 = q(m + 7.5 / uu)
            y0 = q(m - 12.25 / uu)
            self.cropbox = [x0, y0, q(x0 + self.w_user), q(y0 + self.h_user)]
        else:
            self.mediabox = [0.0, 0.0, self.w_user, self.h_user]
            self.cropbox = list(self.mediabox)
        # content transform: drawing user units (origin = CropBox bottom-left of the
        # unreduced drawing) -> page user units: scale by the print factor, then
        # shift to the CropBox origin. Drawing coordinates are already user units.
        self.cm = (f, self.cropbox[0], self.cropbox[1])

    def mm_to_user(self, x_mm: float, y_mm: float) -> tuple[float, float]:
        """Drawing mm -> drawing user units (before the reduction 'cm')."""
        uu = self.user_unit
        return q(x_mm * PT_PER_MM / uu), q(y_mm * PT_PER_MM / uu)

    def user_to_page(self, xu: float, yu: float) -> tuple[float, float]:
        """Drawing user units -> DrawingScale page coordinates (pt), float64."""
        f = self.print_factor
        ux = self.cropbox[0] + f * xu
        uy = self.cropbox[1] + f * yu
        uu = self.user_unit
        return ((ux - self.cropbox[0]) * uu, (self.cropbox[3] - uy) * uu)

    @property
    def unrotated_size_pt(self) -> tuple[float, float]:
        return (
            (self.cropbox[2] - self.cropbox[0]) * self.user_unit,
            (self.cropbox[3] - self.cropbox[1]) * self.user_unit,
        )

    def lw(self, mm: float) -> float:
        return mm * PT_PER_MM / self.user_unit

    # ---- drawing helpers (drawing-mm coordinates) ----
    def add_line(self, line_id, a_mm, b_mm, n=None, nominal_real_mm=None, width_mm=0.25):
        a = self.mm_to_user(*a_mm)
        b = self.mm_to_user(*b_mm)
        self.canvas.line(a[0], a[1], b[0], b[1], self.lw(width_mm))
        ap = self.user_to_page(*a)
        bp = self.user_to_page(*b)
        paper_mm = math.hypot(bp[0] - ap[0], bp[1] - ap[1]) * MM_PER_PT
        entry = {
            "id": line_id,
            "a_user": list(a),
            "b_user": list(b),
            "a_page": list(ap),
            "b_page": list(bp),
            "paper_mm": paper_mm,
        }
        if n is not None:
            entry["scale_n"] = n
            entry["real_mm"] = paper_mm * n / self.print_factor
            entry["nominal_real_mm"] = nominal_real_mm
        self.lines.append(entry)
        return entry

    def add_mark(self, mark_id, x_mm, y_mm, half_mm=4.0, width_mm=0.1):
        p = self.mm_to_user(x_mm, y_mm)
        self.canvas.cross(p[0], p[1], self.lw(half_mm), self.lw(width_mm))
        pp = self.user_to_page(*p)
        self.marks.append({"id": mark_id, "user": list(p), "page": list(pp)})

    def add_region(self, region_id, x0_mm, y0_mm, x1_mm, y1_mm, kind, scale_n=None):
        a = self.user_to_page(*self.mm_to_user(x0_mm, y0_mm))
        b = self.user_to_page(*self.mm_to_user(x1_mm, y1_mm))
        self.canvas.rect(*self.mm_to_user(x0_mm, y0_mm), *self.mm_to_user(x1_mm, y1_mm), self.lw(0.35))
        self.regions.append(
            {
                "id": region_id,
                "rect_page": [min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])],
                "kind": kind,
                "scale_n": scale_n,
            }
        )

    def label(self, s: str, x_mm=10.0, y_mm=None, size_mm=4.0):
        y_mm = self.drawing_h_mm - 12.0 if y_mm is None else y_mm
        x, y = self.mm_to_user(x_mm, y_mm)
        self.canvas.text(x, y, self.lw(size_mm), s)

    # ---- output ----
    def build(self, writer: PdfWriter) -> None:
        f, ox, oy = self.cm
        body = self.canvas.content()
        if f != 1.0 or ox != 0.0 or oy != 0.0:
            content = f"q {num(f)} 0 0 {num(f)} {num(ox)} {num(oy)} cm\n{body}Q\n"
        else:
            content = body
        writer.add_page(self.mediabox, self.cropbox, self.rotation, self.user_unit, content)

    def truth(self, index: int) -> dict:
        w, h = self.unrotated_size_pt
        return {
            "index": index,
            "name": self.name,
            "paper": self.paper,
            "landscape": self.landscape,
            "rotation": self.rotation,
            "user_unit": self.user_unit,
            "crop_offset": self.crop_offset,
            "print_factor": self.print_factor,
            "scale_n": self.scale_n,
            "mediabox_user": self.mediabox,
            "cropbox_user": self.cropbox,
            "unrotated_size_pt": [w, h],
            "unrotated_size_mm": [w * MM_PER_PT, h * MM_PER_PT],
            "lines": self.lines,
            "marks": self.marks,
            "regions": self.regions,
            **self.extra,
        }


def write_pdf(out: Path, filename: str, pages: list[PageSpec]) -> Path:
    w = PdfWriter()
    for p in pages:
        p.build(w)
    pdf = out / filename
    w.save(pdf)
    truth = {
        "pdf": filename,
        "generator_version": GENERATOR_VERSION,
        "pages": [p.truth(i) for i, p in enumerate(pages)],
    }
    (out / (Path(filename).stem + ".json")).write_text(json.dumps(truth, indent=1), encoding="utf-8")
    return pdf


# =============================================================================== reference sets
# (nominal real length mm, scale 1:N): 1 mm .. 50 m, paper 1 mm .. 452 mm
LINE_SET = [
    (1.0, 1.0),
    (10.0, 1.0),
    (100.0, 5.0),
    (1000.0, 20.0),
    (8700.0, 100.0),
    (8700.0, 250.0),
    (69600.0, 300.0),
    (113100.0, 300.0),
    (113100.0, 250.0),
    (50000.0, 1000.0),
    (50000.0, 250.0),
]
ANGLES = [0.0, 90.0, 30.0, 137.5]


def _place_lines(p: PageSpec) -> None:
    short = min(p.drawing_w_mm, p.drawing_h_mm)
    i = 0
    for real, n in LINE_SET:
        paper = real / n
        if paper > 0.6 * short:
            continue
        ang = math.radians(ANGLES[i % len(ANGLES)])
        dx, dy = math.cos(ang) * paper / 2, math.sin(ang) * paper / 2
        cx = p.drawing_w_mm * (0.25 + 0.5 * ((i * 0.618) % 1.0))
        cy = p.drawing_h_mm * (0.25 + 0.5 * ((i * 0.382) % 1.0))
        # keep both ends >= 15 mm from the edge
        cx = min(max(cx, 15 + abs(dx)), p.drawing_w_mm - 15 - abs(dx))
        cy = min(max(cy, 15 + abs(dy)), p.drawing_h_mm - 25 - abs(dy))
        p.add_line(f"L{i}_{real:g}mm_1:{n:g}", (cx - dx, cy - dy), (cx + dx, cy + dy), n, real)
        i += 1


def geometry_set() -> list[PageSpec]:
    pages = []
    for paper, landscape in (("A4", False), ("A3", True), ("A1", True), ("A0", False)):
        for rot in (0, 90, 180, 270):
            for uu in (1.0, 10.0):
                for crop in (False, True):
                    p = PageSpec(
                        name=f"{paper} rot{rot} UU{uu:g} crop{'Y' if crop else 'N'}",
                        paper=paper,
                        landscape=landscape,
                        rotation=rot,
                        user_unit=uu,
                        crop_offset=crop,
                    )
                    p.label(p.name)
                    _place_lines(p)
                    p.add_mark("M1", p.drawing_w_mm * 0.3, p.drawing_h_mm * 0.4)
                    p.add_mark("M2", p.drawing_w_mm * 0.7, p.drawing_h_mm * 0.6)
                    pages.append(p)
    return pages


def _grid(p: PageSpec, n: float, x0, y0, bays_x: int, bays_y: int, bay_mm=8700.0, prefix=""):
    """Structural grid: bays of ``bay_mm`` real, drawn at 1:n from (x0, y0) mm."""
    step = bay_mm / n
    over = 8.0
    xs = [x0 + i * step for i in range(bays_x + 1)]
    ys = [y0 + j * step for j in range(bays_y + 1)]
    for i, x in enumerate(xs):
        p.add_line(f"{prefix}grid_x{i + 1}", (x, ys[0] - over), (x, ys[-1] + over), width_mm=0.18)
        p.canvas.text(*p.mm_to_user(x - 1.2, ys[-1] + over + 2), p.lw(3.0), str(i + 1))
    for j, y in enumerate(ys):
        p.add_line(f"{prefix}grid_y{chr(65 + j)}", (xs[0] - over, y), (xs[-1] + over, y), width_mm=0.18)
        p.canvas.text(*p.mm_to_user(xs[0] - over - 6, y - 1), p.lw(3.0), chr(65 + j))
    inter = []
    for i, x in enumerate(xs):
        for j, y in enumerate(ys):
            pp = p.user_to_page(*p.mm_to_user(x, y))
            inter.append({"id": f"{prefix}{chr(65 + j)}{i + 1}", "i": i, "j": j, "page": list(pp)})
    p.extra.setdefault("grids", []).append(
        {
            "prefix": prefix,
            "scale_n": n,
            "bay_mm": bay_mm,
            "bays_x": bays_x,
            "bays_y": bays_y,
            "intersections": inter,
        }
    )


def acmv_set() -> list[PageSpec]:
    pages = []
    for n, rot, crop in ((250.0, 0, False), (300.0, 0, False), (300.0, 90, True)):
        p = PageSpec(
            name=f"ACMV-like grid 1:{n:g} rot{rot}",
            paper="A1",
            landscape=True,
            rotation=rot,
            crop_offset=crop,
            scale_n=n,
        )
        p.label(f"{p.name}  13 x 8700 = 113100, 8 x 8700 = 69600   SCALE 1:{n:g}")
        _grid(p, n, 120.0, 110.0, 13, 8)
        pages.append(p)

    # mixed page like ACMV-2: NOT TO SCALE location plan + 1:300 site plan
    p = PageSpec(name="mixed NTS + 1:300", paper="A1", landscape=True, scale_n=None)
    p.label("LOCATION PLAN (NOT TO SCALE)   |   SITE PLAN 1:300")
    p.add_region("nts_location", 20, 60, 330, 540, kind="nts")
    for k in range(6):  # deliberately misleading "grid" in the NTS area
        x = 40 + k * 47.3
        p.add_line(f"nts_x{k}", (x, 80), (x, 500), width_mm=0.18)
    p.add_region("site_1_300", 360, 60, 820, 540, kind="scale", scale_n=300.0)
    _grid(p, 300.0, 400.0, 120.0, 5, 3, prefix="site_")
    pages.append(p)
    return pages


def reduced_set() -> list[PageSpec]:
    pages = []
    for f, label in ((1.0, "100%"), (1.0 / math.sqrt(2.0), "70.7%"), (0.5, "50%")):
        p = PageSpec(
            name=f"A1 1:100 printed at {label}",
            paper="A1",
            landscape=True,
            print_factor=f,
            scale_n=100.0,
        )
        p.label(f"SCALE 1:100 @ A1  (this page: {label})")
        _grid(p, 100.0, 150.0, 120.0, 5, 3)
        pages.append(p)
    return pages


def generate(out: Path = DEFAULT_OUT) -> dict[str, Path]:
    out.mkdir(parents=True, exist_ok=True)
    return {
        "geometry": write_pdf(out, "ref_geometry.pdf", geometry_set()),
        "acmv": write_pdf(out, "ref_acmv_grid.pdf", acmv_set()),
        "reduced": write_pdf(out, "ref_reduced.pdf", reduced_set()),
    }


def load_truth(pdf: Path) -> dict:
    return json.loads(pdf.with_suffix(".json").read_text(encoding="utf-8"))


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_OUT
    for k, v in generate(target).items():
        print(f"{k}: {v}")
