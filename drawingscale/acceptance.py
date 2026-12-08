"""Acceptance check for a REAL drawing set (run on the computer that has the PDF).

    python -m drawingscale.acceptance DRAWING.pdf [--csv EXPORT.csv] [--pages 1,3,10] [--out REPORT.md]

What it checks, and writes to a Markdown report (Chinese) to send back:

1. Page facts: size on paper, ISO size, /Rotate, /UserUnit, boxes, the
   drawing number and the scale texts printed on each page (title block /
   view titles), so the scales can be compared with the drawing list.
2. Display alignment on the real file: straight horizontal/vertical vector
   lines are rendered exactly like the viewer does, the line centre is found in
   the pixels and compared with the line's page coordinate. This catches any
   rotation / CropBox / UserUnit mistake on these particular files.
3. Manual measurements made in the app and exported as CSV: every row whose
   note contains "期望 <number>" (or "期望 拒绝" for a measurement that must
   be refused) is checked against the user's requirement: the error, converted
   back to paper (divide by the scale), must be <= 0.3 mm, and the pointing
   precision at the zoom used must be <= 0.3 mm on paper. Whether the error is
   also inside ±U is reported separately: ±U only covers screen resolution,
   not how precisely a person aims, nor drawings not drawn exactly to their
   dimension strings.

No Qt needed. Nothing leaves the machine; the report is a local file.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import math
import platform
import random
import re
import sys
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

import numpy as np

from drawingscale import __version__
from drawingscale.core.affine import page_rotation
from drawingscale.core.measure import DEFAULT_PAPER_TOLERANCE_MM
from drawingscale.core.units import PT_TO_MM, nearest_iso_size
from drawingscale.pdf.backend import PdfBackend, PdfDocument

SCALE_RE = re.compile(r"(?<![\d.])1\s*[:：]\s*\d{1,5}(?:\.\d+)?(?![\d.])")
NTS_RE = re.compile(r"\bN\.?\s?T\.?\s?S\b\.?|NOT\s+TO\s+SCALE", re.I)
AS_SHOWN_RE = re.compile(r"AS\s+SHOWN", re.I)
EXPECT_RE = re.compile(r"(?:期望|expect(?:ed)?)\s*[:：=]?\s*([0-9][0-9\s, ]*(?:\.[0-9]+)?)", re.I)
EXPECT_REFUSED_RE = re.compile(r"(?:期望|expect(?:ed)?)\s*[:：=]?\s*(?:拒绝|refused?|—|-)", re.I)

#: alignment pass limit: 95 % of samples within this many RENDER pixels
ALIGN_LIMIT_PX = 0.5


# =============================================================================== page facts
@dataclass
class PageSummary:
    index: int
    width_mm: float  # as displayed (after /Rotate)
    height_mm: float
    iso: str
    rotation: int
    user_unit: float
    mediabox: tuple
    cropbox: tuple
    n_segments: int
    drawing_numbers: list[str] = field(default_factory=list)
    scale_texts: list[str] = field(default_factory=list)


def summarize_page(doc: PdfDocument, index: int, dwg_prefix: str = "ACMV") -> PageSummary:
    info = doc.page_info(index)
    w, h = (info.height, info.width) if info.rotation in (90, 270) else (info.width, info.height)
    wmm, hmm = w * PT_TO_MM, h * PT_TO_MM
    iso = nearest_iso_size(wmm, hmm)
    lines = doc.text_lines(index)
    dwg_re = re.compile(rf"{re.escape(dwg_prefix)}\s*-\s*\d{{1,3}}[A-Z]?", re.I) if dwg_prefix else None
    dwgs: list[str] = []
    scales: list[str] = []
    for _bbox, text in lines:
        t = " ".join(text.split())
        if dwg_re is not None:
            for m in dwg_re.findall(t):
                m = re.sub(r"\s+", "", m).upper()
                if m not in dwgs:
                    dwgs.append(m)
        if SCALE_RE.search(t) or NTS_RE.search(t) or AS_SHOWN_RE.search(t):
            s = t if len(t) <= 70 else t[:67] + "…"
            if s not in scales:
                scales.append(s)
    return PageSummary(
        index=index,
        width_mm=wmm,
        height_mm=hmm,
        iso="" if iso is None else iso[0],
        rotation=info.rotation,
        user_unit=info.user_unit,
        mediabox=info.mediabox_raw,
        cropbox=info.cropbox_raw,
        n_segments=len(doc.line_segments(index)),
        drawing_numbers=dwgs[:4],
        scale_texts=scales[:8],
    )


# =============================================================================== alignment
@dataclass
class AlignmentStats:
    index: int
    n_candidates: int
    n_used: int
    errors_px: list[float]
    scale: float
    n_tried: int = 0
    n_blank: int = 0  # windows with no ink at all although a vector line should be there

    @property
    def abs_errors(self) -> np.ndarray:
        return np.abs(np.asarray(self.errors_px, dtype=np.float64))

    @property
    def median_px(self) -> float | None:
        return float(np.median(self.abs_errors)) if self.n_used else None

    @property
    def p95_px(self) -> float | None:
        return float(np.percentile(self.abs_errors, 95)) if self.n_used else None

    @property
    def max_px(self) -> float | None:
        return float(self.abs_errors.max()) if self.n_used else None

    @property
    def bias_px(self) -> float | None:
        return float(np.mean(self.errors_px)) if self.n_used else None

    @property
    def max_mm(self) -> float | None:
        return None if not self.n_used else self.max_px / self.scale * PT_TO_MM

    @property
    def blank_fraction(self) -> float:
        return self.n_blank / self.n_tried if self.n_tried else 0.0

    @property
    def verdict(self) -> str:
        if self.n_tried >= 10 and self.blank_fraction > 0.5:
            return "可疑：线不在应在的位置"
        if self.n_used < 5:
            return "样本不足"
        return "通过" if self.p95_px <= ALIGN_LIMIT_PX else "不通过"


def _ink(rgb: np.ndarray) -> np.ndarray:
    """0..1 'not white' for black AND coloured lines."""
    return (255.0 - rgb.min(axis=2).astype(np.float64)) / 255.0


def _single_peak(profile: np.ndarray, min_peak: float = 0.15) -> float | None:
    """Centroid (pixel units, 0 = edge of first pixel) of ONE clear peak, else None."""
    p = profile - float(np.median(profile))
    m = float(p.max())
    if m < min_peak:
        return None
    mask = p >= 0.5 * m
    idx = np.nonzero(mask)[0]
    if idx[-1] - idx[0] + 1 != idx.size:  # two or more separate peaks: ambiguous
        return None
    if idx[0] == 0 or idx[-1] == p.size - 1:  # touches the window edge
        return None
    w = np.where(mask, p, 0.0)
    return float((w * (np.arange(p.size) + 0.5)).sum() / w.sum())


def _image(img) -> np.ndarray:
    a = np.frombuffer(img.samples, dtype=np.uint8).reshape(img.height, img.stride)
    return a[:, : img.width * 3].reshape(img.height, img.width, 3)


def alignment_check(
    doc: PdfDocument,
    index: int,
    scale: float = 4.0,
    max_samples: int = 40,
    min_len_mm: float = 10.0,
    across_pt: float = 3.0,
    along_pt: float = 2.0,
) -> AlignmentStats:
    """Rendered line centres vs. their page coordinates (device px at ``scale`` px/pt)."""
    info = doc.page_info(index)
    rot = page_rotation(info.rotation, info.width, info.height)
    min_len = min_len_mm / PT_TO_MM
    cands = []
    for x0, y0, x1, y1 in doc.line_segments(index):
        length = math.hypot(x1 - x0, y1 - y0)
        if length < min_len:
            continue
        if abs(x1 - x0) > 1e-3 * length and abs(y1 - y0) > 1e-3 * length:
            continue  # not axis-aligned
        rx0, ry0 = rot.apply(x0, y0)
        rx1, ry1 = rot.apply(x1, y1)
        cands.append((rx0, ry0, rx1, ry1))
    rng = random.Random(1000 + index)
    order = list(range(len(cands)))
    rng.shuffle(order)
    errors: list[float] = []
    tried = blank = 0
    for k in order:
        if len(errors) >= max_samples or tried >= 6 * max_samples:
            break
        tried += 1
        rx0, ry0, rx1, ry1 = cands[k]
        horizontal = abs(ry1 - ry0) < abs(rx1 - rx0)
        mx, my = (rx0 + rx1) / 2.0, (ry0 + ry1) / 2.0
        if horizontal:
            clip = (mx - along_pt, my - across_pt, mx + along_pt, my + across_pt)
        else:
            clip = (mx - across_pt, my - along_pt, mx + across_pt, my + along_pt)
        try:
            img = doc.render(index, scale, clip)
        except Exception:  # pragma: no cover - renderer problem on odd content
            continue
        ink = _ink(_image(img))
        if ink.size == 0 or ink.max() < 0.15:
            blank += 1
            continue
        if horizontal:
            c = _single_peak(ink.mean(axis=1))
            if c is None:
                continue
            row = ink[min(ink.shape[0] - 1, int(c)), :]
            if (row > 0.3 * row.max()).mean() < 0.9:  # line must run through the window
                continue
            errors.append(img.y0 + c - my * scale)
        else:
            c = _single_peak(ink.mean(axis=0))
            if c is None:
                continue
            col = ink[:, min(ink.shape[1] - 1, int(c))]
            if (col > 0.3 * col.max()).mean() < 0.9:
                continue
            errors.append(img.x0 + c - mx * scale)
    return AlignmentStats(index, len(cands), len(errors), errors, scale, tried, blank)


# =============================================================================== CSV check
@dataclass
class CsvCheck:
    row: int
    page: str
    note: str
    expected: float | None  # None = expected refusal
    real: float | None
    u: float | None
    k: float | None  # mm real per pt (scale used)
    paper_ok: bool | None  # pointing precision on paper <= tolerance
    reason: str
    tolerance_mm: float = DEFAULT_PAPER_TOLERANCE_MM

    @property
    def error(self) -> float | None:
        if self.expected is None or self.real is None:
            return None
        return self.real - self.expected

    @property
    def paper_error_mm(self) -> float | None:
        """|real - expected| expressed on paper (mm) = error / N."""
        if self.error is None or not self.k:
            return None
        return abs(self.error) * PT_TO_MM / self.k

    @property
    def within_u(self) -> bool | None:
        if self.error is None or self.u is None:
            return None
        return abs(self.error) <= self.u

    @property
    def passed(self) -> bool:
        if self.expected is None:  # must be refused
            return self.real is None
        pe = self.paper_error_mm
        return pe is not None and pe <= self.tolerance_mm and bool(self.paper_ok)


def _f(s: str) -> float | None:
    s = (s or "").strip().replace("\u202f", "").replace(",", "")
    try:
        return float(s)
    except ValueError:
        return None


def evaluate_csv(path: str | Path, tolerance_mm: float = DEFAULT_PAPER_TOLERANCE_MM) -> tuple[list[CsvCheck], int]:
    """Returns (checks for rows with an expectation, total row count)."""
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    out = []
    for r in rows:
        note = r.get("备注", "")
        if EXPECT_REFUSED_RE.search(note):
            expected = None
        else:
            m = EXPECT_RE.search(note)
            if not m:
                continue
            expected = _f(re.sub(r"\s", "", m.group(1)))
            if expected is None:
                continue
        out.append(
            CsvCheck(
                row=int(r["序号"]),
                page=r["页码"],
                note=note,
                expected=expected,
                real=_f(r.get("真实长度(mm,原始)", "")),
                u=_f(r.get("真实长度±U(mm)", "")),
                k=_f(r.get("比例k(mm/pt)", "")),
                paper_ok={"是": True, "否": False}.get(r.get("是否≤容差", "")),
                reason=r.get("不能计算真实长度的原因", ""),
                tolerance_mm=tolerance_mm,
            )
        )
    return out, len(rows)


# =============================================================================== report
def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _g(v: float | None, fmt: str = ".3f") -> str:
    return "—" if v is None else format(v, fmt)


def _environment(backend: PdfBackend) -> list[tuple[str, str]]:
    env = [
        ("平台", f"{platform.system()} {platform.release()} ({platform.machine()})"),
        ("Python", sys.version.split()[0]),
        ("DrawingScale", __version__),
        ("PDF 组件", f"{backend.name} {backend.version}"),
        ("NumPy", np.__version__),
    ]
    try:  # optional: the GUI toolkit is not needed for this check
        import PySide6
        from PySide6 import QtCore

        env.append(("PySide6 / Qt", f"{PySide6.__version__} / {QtCore.qVersion()}"))
    except Exception:
        pass
    return env


def build_report(
    pdf: Path,
    backend: PdfBackend,
    doc: PdfDocument,
    pages: list[int],
    summaries: list[PageSummary],
    aligns: list[AlignmentStats],
    csv_path: Path | None,
    checks: list[CsvCheck] | None,
    csv_rows: int,
) -> str:
    o: list[str] = []
    o.append("# DrawingScale 实图验收报告")
    o.append("")
    o.append(f"生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M')}　（请把整份文件发回）")
    o.append("")
    o.append("## 环境")
    o.append("")
    o.append("| 项目 | 值 |")
    o.append("|---|---|")
    for k, v in _environment(backend):
        o.append(f"| {k} | {v} |")
    o.append(f"| 文件 | {pdf.name}（{doc.page_count} 页，SHA-256 {_sha256(pdf)[:16]}…） |")
    o.append("")

    # ---- 1
    o.append("## 1. 每页基本信息")
    o.append("")
    o.append("页面尺寸按屏幕显示方向（已含 /Rotate）。“图上比例文字”是从 PDF 文字里找到的含比例的行，"
             "用来和图纸目录核对，软件不会自动采用它。")
    o.append("")
    o.append("| 页 | 图号（识别） | 尺寸 mm | 纸张 | 旋转 | UserUnit | 矢量线段 | 图上比例文字 |")
    o.append("|---|---|---|---|---|---|---|---|")
    for s in summaries:
        o.append(
            f"| {s.index + 1} | {', '.join(s.drawing_numbers) or '—'} | {s.width_mm:.1f} × {s.height_mm:.1f} | "
            f"{s.iso or '非标准'} | {s.rotation} | {s.user_unit:g} | {s.n_segments} | "
            f"{'<br>'.join(t.replace('|', '/') for t in s.scale_texts) or '—'} |"
        )
    o.append("")

    # ---- 2
    o.append("## 2. 显示对齐（屏幕上看到的线 = 软件计算用的坐标）")
    o.append("")
    o.append(f"每页随机取水平/竖直的矢量线，按软件显示的方式渲染（{aligns[0].scale if aligns else 4:g} 像素/pt），"
             f"在像素里找线的中心，和这条线的页面坐标比较。要求 95% 的样本误差 ≤ {ALIGN_LIMIT_PX} 像素。")
    o.append("")
    o.append("| 页 | 候选线 | 尝试 | 空白窗口 | 采样 | 中位误差 px | 95% 误差 px | 最大 px | 最大（图纸 mm） | 平均偏差 px | 结论 |")
    o.append("|---|---|---|---|---|---|---|---|---|---|---|")
    for a in aligns:
        o.append(
            f"| {a.index + 1} | {a.n_candidates} | {a.n_tried} | {a.n_blank} | {a.n_used} | {_g(a.median_px)} | {_g(a.p95_px)} | "
            f"{_g(a.max_px)} | {_g(a.max_mm, '.4f')} | {_g(a.bias_px, '+.3f')} | {a.verdict} |"
        )
    o.append("")

    # ---- 3
    o.append("## 3. 人工测量核对（来自软件导出的 CSV）")
    o.append("")
    if checks is None:
        o.append("没有提供 CSV（运行时加 `--csv 文件名.csv`）。")
    else:
        o.append(f"CSV：{csv_path.name}，共 {csv_rows} 条测量，其中 {len(checks)} 条在备注里写了“期望 …”。")
        o.append(f"通过条件（你的要求）：误差换算到图纸上 ≤ {DEFAULT_PAPER_TOLERANCE_MM} mm，"
                 f"且点选时的放大倍数足够（图纸上点选误差 ≤ {DEFAULT_PAPER_TOLERANCE_MM} mm）。"
                 "“期望 拒绝”表示这条必须不给真实长度。")
        o.append("“在 ±U 内”只作参考：±U 只含屏幕分辨率，不含人手点偏、也不含图纸本身没按标注尺寸画准。")
        o.append("")
        o.append("| # | 页 | 备注 | 期望 mm | 软件值 mm | 差 mm | 换算到图纸 mm | ±U mm | 在 ±U 内 | 放大足够 | 结论 |")
        o.append("|---|---|---|---|---|---|---|---|---|---|---|")
        yn = {True: "是", False: "否", None: "—"}
        for c in checks:
            exp = "拒绝" if c.expected is None else f"{c.expected:g}"
            real = "—（" + (c.reason or "无") + "）" if c.real is None else f"{c.real:.3f}"
            err = "—" if c.error is None else f"{c.error:+.3f}"
            pe = "—" if c.paper_error_mm is None else f"{c.paper_error_mm:.3f}"
            u = "—" if c.u is None else f"{c.u:g}"
            o.append(f"| {c.row} | {c.page} | {c.note.replace('|', '/')} | {exp} | {real} | {err} | {pe} | {u} | "
                     f"{yn[c.within_u]} | {yn[c.paper_ok]} | {'通过' if c.passed else '**不通过**'} |")
    o.append("")

    # ---- summary
    o.append("## 结论")
    o.append("")
    bad_align = [a.index + 1 for a in aligns if a.verdict not in ("通过", "样本不足")]
    few = [a.index + 1 for a in aligns if a.verdict == "样本不足"]
    o.append(f"- 显示对齐：检查 {len(aligns)} 页，不通过 {len(bad_align)} 页"
             + (f"（第 {', '.join(map(str, bad_align))} 页）" if bad_align else "")
             + (f"；样本不足 {len(few)} 页（第 {', '.join(map(str, few))} 页，多为图很少的封面/说明页）" if few else ""))
    if checks is not None:
        nf = sum(1 for c in checks if not c.passed)
        o.append(f"- 人工测量：{len(checks)} 条有期望值，不通过 {nf} 条")
    o.append("")
    return "\n".join(o)


def parse_pages(spec: str | None, count: int) -> list[int]:
    if not spec:
        return list(range(count))
    out: list[int] = []
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            a, b = part.split("-", 1)
            out.extend(range(int(a) - 1, int(b)))
        else:
            out.append(int(part) - 1)
    return [p for p in out if 0 <= p < count]


def main(argv: list[str] | None = None, backend: PdfBackend | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m drawingscale.acceptance",
                                 description="DrawingScale 实图验收：生成报告发回给开发者")
    ap.add_argument("pdf", help="图纸 PDF")
    ap.add_argument("--csv", help="在软件里导出的测量记录 CSV（备注里写“期望 69600”）")
    ap.add_argument("--pages", help="只检查这些页（从 1 开始），如 1,3,10-12；默认全部")
    ap.add_argument("--out", help="报告文件（默认：PDF 同名 _验收报告.md，放在当前目录）")
    ap.add_argument("--dwg-prefix", default="ACMV", help="图号前缀，用于识别每页图号（默认 ACMV）")
    ap.add_argument("--samples", type=int, default=40, help="每页对齐检查的采样线数（默认 40）")
    args = ap.parse_args(argv)

    if backend is None:
        from drawingscale.pdf.mupdf_backend import MupdfBackend

        backend = MupdfBackend()
    pdf = Path(args.pdf)
    doc = backend.open(pdf, compute_hash=False)
    try:
        pages = parse_pages(args.pages, doc.page_count)
        summaries, aligns = [], []
        for i in pages:
            print(f"检查第 {i + 1}/{doc.page_count} 页…", flush=True)
            summaries.append(summarize_page(doc, i, args.dwg_prefix))
            aligns.append(alignment_check(doc, i, max_samples=args.samples))
        checks, n_rows, csv_path = None, 0, None
        if args.csv:
            csv_path = Path(args.csv)
            checks, n_rows = evaluate_csv(csv_path)
        text = build_report(pdf, backend, doc, pages, summaries, aligns, csv_path, checks, n_rows)
    finally:
        doc.close()
    out = Path(args.out) if args.out else Path.cwd() / f"{pdf.stem}_验收报告.md"
    out.write_text(text, encoding="utf-8")
    print(f"\n报告已写入：{out}")
    bad = any(a.verdict not in ("通过", "样本不足") for a in aligns) or (checks is not None and any(not c.passed for c in checks))
    print("有不通过的项目，请把报告发回。" if bad else "全部通过（样本不足的页除外）。请把报告发回。")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
