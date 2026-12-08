"""One open PDF + its scales, regions and measurement history (no Qt).

The GUI calls only this class to set scales and record measurements, so all
rules live here and are tested without a screen:

* Each page has a page-level scale; each region has its own scale. A region
  NEVER inherits the page scale (that would silently reuse a scale that the
  drawing says does not apply).
* A and B must be in the same zone (same region, or both outside all regions).
* A scale is valid only for the exact page key (file SHA-256 + page index +
  page geometry) it was set for. If the file at the same path has changed,
  the old scale is shown as INVALID (not silently reused, not silently
  dropped) until the user re-confirms it.
* Measurements store page coordinates + the calibration id; displayed values
  are recomputed from these immutable inputs, so they never drift.
"""

from __future__ import annotations

import csv
import io
from dataclasses import dataclass, replace
from pathlib import Path

from drawingscale.core.calibration import (
    Calibration,
    Method,
    ReferenceLine,
    Region,
    ScaleStatus,
    make_known_distance,
    make_nominal,
    make_not_to_scale,
    resolve_zone,
    verify_nominal,
)
from drawingscale.core.measure import (
    DEFAULT_PAPER_TOLERANCE_MM,
    MeasurementResult,
    ResolvedScale,
    compute,
)
from drawingscale.core.model import Measurement, PageKey, PagePoint, RectPt, new_id
from drawingscale.core.present import calibration_text, result_text, scale_n_text
from drawingscale.pdf.backend import PdfDocument
from drawingscale.store import Store

PAGE_ZONE = ""  # zone key of the page-level scale


@dataclass(frozen=True)
class ScaleInfo:
    """What applies to one zone right now (for the scale panel / status bar)."""

    resolved: ResolvedScale
    zone_id: str  # PAGE_ZONE or region id
    zone_label: str
    previous: Calibration | None = None  # scale of the previous file version (if INVALID)


class DocumentSession:
    def __init__(self, store: Store, doc: PdfDocument, tolerance_mm: float = DEFAULT_PAPER_TOLERANCE_MM):
        self.store = store
        self.doc = doc
        self.sha = doc.sha256
        self.tolerance_mm = tolerance_mm
        self.previous_shas = store.remember_document(doc.path, doc.sha256, doc.page_count)

    # ------------------------------------------------------------------ keys / regions
    def page_key(self, page: int) -> PageKey:
        return PageKey(self.sha, page, self.doc.page_info(page).geometry)

    def regions(self, page: int) -> list[Region]:
        return [r for r, _ in self.store.regions(self.sha, page)]

    def region(self, page: int, region_id: str) -> Region | None:
        for r in self.regions(page):
            if r.id == region_id:
                return r
        return None

    def add_region(self, page: int, rect: RectPt, label: str = "") -> Region:
        if rect.width <= 0 or rect.height <= 0:
            raise ValueError("region must have a non-zero area")
        n = len(self.regions(page)) + 1
        reg = Region(new_id(), rect, label or f"区域 {n}")
        self.store.add_region(self.page_key(page), reg)
        return reg

    def delete_region(self, region_id: str) -> None:
        self.store.delete_region(region_id)

    def zone_label(self, page: int, zone_id: str) -> str:
        if zone_id == PAGE_ZONE:
            return "整页"
        r = self.region(page, zone_id)
        return r.label if r else "（已删除的区域）"

    # ------------------------------------------------------------------ scales
    def _previous_calibration(self, page: int, zone_id: str) -> Calibration | None:
        if zone_id != PAGE_ZONE:
            return None  # regions are tied to one file version
        for sha in self.previous_shas:
            b = self.store.current_binding(sha, page, PAGE_ZONE)
            if b is not None and b.calibration_id is not None:
                return self.store.get_calibration(b.calibration_id)
        return None

    def scale(self, page: int, zone_id: str = PAGE_ZONE) -> ScaleInfo:
        label = self.zone_label(page, zone_id)
        b = self.store.current_binding(self.sha, page, zone_id)
        if b is None:
            prev = self._previous_calibration(page, zone_id)
            if prev is not None:
                return ScaleInfo(
                    ResolvedScale(
                        ScaleStatus.INVALID,
                        None,
                        label,
                        f"文件已改变（与上次打开的不是同一版本），原比例 {calibration_text(prev)} 已失效，请重新确认",
                    ),
                    zone_id,
                    label,
                    prev,
                )
            reason = "本页未设定比例" if zone_id == PAGE_ZONE else f"区域“{label}”未设定比例"
            return ScaleInfo(ResolvedScale(ScaleStatus.UNSET, None, label, reason), zone_id, label)
        if b.calibration_id is None:
            reason = "本页未设定比例" if zone_id == PAGE_ZONE else f"区域“{label}”未设定比例"
            return ScaleInfo(ResolvedScale(ScaleStatus.UNSET, None, label, reason), zone_id, label)
        cal = self.store.get_calibration(b.calibration_id)
        if cal is None:
            return ScaleInfo(
                ResolvedScale(ScaleStatus.INVALID, None, label, "比例数据缺失，请重新设定"), zone_id, label
            )
        if b.page_key != self.page_key(page):
            return ScaleInfo(
                ResolvedScale(
                    ScaleStatus.INVALID,
                    None,
                    label,
                    f"页面尺寸/旋转已改变，原比例 {calibration_text(cal)} 已失效，请重新确认",
                ),
                zone_id,
                label,
                cal,
            )
        return ScaleInfo(ResolvedScale(cal.status, cal, label, ""), zone_id, label)

    def _set(self, page: int, zone_id: str, cal: Calibration) -> Calibration:
        cur = self.scale(page, zone_id)
        old = cur.resolved.calibration or cur.previous
        if old is not None and cal.supersedes is None:
            cal = replace(cal, supersedes=old.id)
        self.store.save_calibration(cal)
        self.store.bind(self.page_key(page), zone_id, cal.id)
        return cal

    def set_nominal(self, page: int, n: float, zone_id: str = PAGE_ZONE) -> Calibration:
        return self._set(page, zone_id, make_nominal(n))

    def set_not_to_scale(self, page: int, zone_id: str = PAGE_ZONE) -> Calibration:
        return self._set(page, zone_id, make_not_to_scale())

    def clear_scale(self, page: int, zone_id: str = PAGE_ZONE) -> None:
        self.store.bind(self.page_key(page), zone_id, None)

    def zone_for_points(self, page: int, a: PagePoint, b: PagePoint) -> tuple[bool, str, str]:
        """(ok, zone_id, reason)."""
        z = resolve_zone(self.regions(page), a, b)
        if not z.ok:
            return False, PAGE_ZONE, z.reason
        return True, (PAGE_ZONE if z.region is None else z.region.id), ""

    def calibrate(self, page: int, a: PagePoint, b: PagePoint, known_mm: float, sigma_known_mm: float = 0.0):
        """Known-distance calibration of the zone containing A and B. Returns the new calibration."""
        ok, zone_id, reason = self.zone_for_points(page, a, b)
        if not ok:
            raise ValueError(reason)
        ref = ReferenceLine(a, b, known_mm, sigma_known_mm)
        cur = self.scale(page, zone_id).resolved.calibration
        nominal = cur.nominal_n if cur is not None else None
        return self._set(page, zone_id, make_known_distance(ref, nominal))

    def verify(self, page: int, a: PagePoint, b: PagePoint, known_mm: float, sigma_known_mm: float = 0.0):
        """Check the zone's nominal (title-block) scale against a known distance."""
        ok, zone_id, reason = self.zone_for_points(page, a, b)
        if not ok:
            raise ValueError(reason)
        info = self.scale(page, zone_id)
        cal = info.resolved.calibration
        if cal is None or cal.nominal_n is None or cal.method is not Method.NOMINAL:
            raise ValueError("请先选择图签标注的比例（如 1:250），再核对")
        new = verify_nominal(cal, ReferenceLine(a, b, known_mm, sigma_known_mm))
        self.store.save_calibration(new)
        self.store.bind(self.page_key(page), zone_id, new.id)
        return new

    def reconfirm_previous(self, page: int) -> Calibration:
        """User confirms that the previous version's page scale still applies to this page."""
        info = self.scale(page, PAGE_ZONE)
        prev = info.previous
        if prev is None:
            raise ValueError("没有需要重新确认的比例")
        new = replace(prev, id=new_id(), supersedes=prev.id, note=(prev.note + " 重新确认").strip())
        self.store.save_calibration(new)
        self.store.bind(self.page_key(page), PAGE_ZONE, new.id)
        return new

    # ------------------------------------------------------------------ measuring
    def resolve(self, page: int, a: PagePoint, b: PagePoint) -> tuple[ResolvedScale, str | None]:
        ok, zone_id, reason = self.zone_for_points(page, a, b)
        if not ok:
            return ResolvedScale.blocked(reason, ScaleStatus.UNSET), None
        return self.scale(page, zone_id).resolved, zone_id

    def preview(self, page: int, a: PagePoint, b: PagePoint) -> MeasurementResult:
        rs, _ = self.resolve(page, a, b)
        return compute(a, b, self.doc.page_info(page).rotation, rs, self.tolerance_mm)

    def measure(self, page: int, a: PagePoint, b: PagePoint, note: str = "") -> tuple[Measurement, MeasurementResult]:
        rs, zone_id = self.resolve(page, a, b)
        r = compute(a, b, self.doc.page_info(page).rotation, rs, self.tolerance_mm)
        cal = rs.calibration  # also kept for NOT TO SCALE (records why no real length)
        m = Measurement(
            id=new_id(),
            page=self.page_key(page),
            a=a,
            b=b,
            zone_id=zone_id,
            calibration_id=None if cal is None else cal.id,
            note=note,
            blocked_reason=r.real_blocked_reason,
            blocked_status="" if cal is not None else rs.status.value,
        )
        self.store.add_measurement(m)
        return m, self.result_of(m)

    def result_of(self, m: Measurement) -> MeasurementResult:
        """Recompute a stored measurement from its immutable inputs."""
        cal = self.store.get_calibration(m.calibration_id) if m.calibration_id else None
        if cal is not None:
            rs = ResolvedScale(cal.status, cal, self.zone_label(m.page.page_index, m.zone_id or PAGE_ZONE), "")
        else:
            status = ScaleStatus(m.blocked_status) if m.blocked_status else ScaleStatus.UNSET
            rs = ResolvedScale.blocked(m.blocked_reason or "本页未设定比例", status)
        return compute(m.a, m.b, m.page.geometry.rotation, rs, self.tolerance_mm)

    def calibration_of(self, m: Measurement) -> Calibration | None:
        return self.store.get_calibration(m.calibration_id) if m.calibration_id else None

    def history(self, page: int | None = None) -> list[Measurement]:
        return self.store.measurements(self.sha, page)

    def delete_measurement(self, mid: str) -> None:
        self.store.delete_measurement(mid)

    def set_note(self, mid: str, note: str) -> None:
        self.store.set_measurement_note(mid, note)

    # ------------------------------------------------------------------ export
    CSV_HEADER = [
        "序号", "页码", "区域", "备注",
        "图纸长度", "图纸长度±U(mm)", "图纸ΔX", "图纸ΔY",
        "比例", "比例状态", "真实长度", "真实长度±U(mm)", "真实ΔX", "真实ΔY",
        "不能计算真实长度的原因", "图纸上误差U(mm)", "是否≤容差",
        "A_x(pt)", "A_y(pt)", "B_x(pt)", "B_y(pt)", "A_σ(pt)", "B_σ(pt)",
        "长度(pt,原始)", "真实长度(mm,原始)", "比例k(mm/pt)", "比例相对不确定度u_k",
        "校准ID", "文件SHA-256", "时间(UTC)",
    ]

    def export_csv(self, path: str | Path, measurements: list[Measurement] | None = None,
                   user_max: int | None = None) -> Path:
        """UTF-8 with BOM (opens correctly in Excel). Display columns are rounded
        exactly as on screen; raw columns keep full float64 (repr)."""
        ms = self.history() if measurements is None else measurements
        buf = io.StringIO()
        w = csv.writer(buf)
        w.writerow(self.CSV_HEADER)
        for i, m in enumerate(ms, 1):
            r = self.result_of(m)
            cal = self.calibration_of(m)
            t = result_text(r, cal, user_max)
            w.writerow([
                i, m.page.page_index + 1, self.zone_label(m.page.page_index, m.zone_id or PAGE_ZONE), m.note,
                _num_part(t.paper), _u_part(t.paper), _num_part(t.paper_dx), _num_part(t.paper_dy),
                scale_n_text(cal.effective_n, cal.u_k) if cal is not None and cal.effective_n else t.scale,
                r.status.label_zh,
                _num_part(t.real), _u_part(t.real), _num_part(t.real_dx), _num_part(t.real_dy),
                r.real_blocked_reason,
                repr(r.paper_equiv_expanded_mm), "是" if r.within_tolerance else "否",
                repr(m.a.x), repr(m.a.y), repr(m.b.x), repr(m.b.y), repr(m.a.sigma), repr(m.b.sigma),
                repr(r.length_pt), "" if r.real is None else repr(r.real.value),
                "" if cal is None or cal.k_mm_per_pt is None else repr(cal.k_mm_per_pt),
                "" if cal is None or cal.u_k is None else repr(cal.u_k),
                m.calibration_id or "", m.page.doc_sha256, m.created_at,
            ])
        p = Path(path)
        p.write_text(buf.getvalue(), encoding="utf-8-sig", newline="")
        return p


def _num_part(s: str) -> str:
    """'113 100 ± 40 mm' -> '113100' (no grouping, Excel-friendly)."""
    if s == "—":
        return ""
    return s.split(" ± ")[0].replace(" mm", "").replace(" ", "")


def _u_part(s: str) -> str:
    if " ± " not in s:
        return ""
    return s.split(" ± ")[1].replace(" mm", "").replace(" ", "")
