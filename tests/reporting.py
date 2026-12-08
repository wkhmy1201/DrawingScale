"""Collects reference-vs-software comparisons and writes docs/TEST_REPORT.md.

Tests call the ``record`` fixture (see conftest.py) for every numeric comparison
against a known truth. Each row records the reference value, the software value,
absolute / relative error, the tolerance and the test conditions.
"""

from __future__ import annotations

import math
import platform
import sys
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path


@dataclass
class Row:
    test: str
    case: str
    reference: float
    measured: float
    tolerance: float
    unit: str
    conditions: dict = field(default_factory=dict)

    @property
    def abs_err(self) -> float:
        return abs(self.measured - self.reference)

    @property
    def rel_err(self) -> float | None:
        if self.reference == 0:
            return None
        return self.abs_err / abs(self.reference)

    @property
    def passed(self) -> bool:
        return math.isfinite(self.measured) and self.abs_err <= self.tolerance


def fmt(v: float | None) -> str:
    if v is None:
        return "—"
    if v == 0:
        return "0"
    return f"{v:.10g}"


def fmt_err(v: float | None) -> str:
    """Errors that are exactly zero are reported as 'below resolution', never 0."""
    if v is None:
        return "—"
    if v == 0.0:
        return "低于分辨率"
    return f"{v:.3g}"


class ReportCollector:
    def __init__(self) -> None:
        self.rows: list[Row] = []
        self.outcomes: dict[str, str] = {}

    def add(self, row: Row) -> Row:
        self.rows.append(row)
        return row

    # --------------------------------------------------------------- environment
    @staticmethod
    def environment() -> list[tuple[str, str]]:
        env = [
            ("日期", datetime.now().strftime("%Y-%m-%d %H:%M")),
            ("平台", f"{platform.system()} {platform.release()} ({platform.machine()})"),
            ("Python", sys.version.split()[0]),
        ]
        try:
            import drawingscale

            env.append(("DrawingScale", drawingscale.__version__))
        except Exception:  # pragma: no cover
            pass
        try:
            import pymupdf

            env.append(("PyMuPDF", f"{pymupdf.__version__} (MuPDF {pymupdf.mupdf_version})"))
        except Exception:  # pragma: no cover
            pass
        try:
            import numpy

            env.append(("NumPy", numpy.__version__))
        except Exception:  # pragma: no cover
            pass
        try:
            import PySide6
            from PySide6 import QtCore

            env.append(("PySide6 / Qt", f"{PySide6.__version__} / {QtCore.qVersion()}"))
        except Exception:  # pragma: no cover
            pass
        return env

    # --------------------------------------------------------------- output
    def write(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        n_pass = sum(1 for o in self.outcomes.values() if o == "passed")
        n_fail = sum(1 for o in self.outcomes.values() if o == "failed")
        n_skip = sum(1 for o in self.outcomes.values() if o == "skipped")
        r_pass = sum(1 for r in self.rows if r.passed)
        r_fail = len(self.rows) - r_pass

        out: list[str] = []
        out.append("# DrawingScale 测试报告")
        out.append("")
        out.append("> 本文件由 `pytest --write-report` 自动生成，请勿手工修改。")
        out.append("")
        out.append("## 运行环境")
        out.append("")
        out.append("| 项目 | 值 |")
        out.append("|---|---|")
        for k, v in self.environment():
            out.append(f"| {k} | {v} |")
        out.append("")
        out.append("## 汇总")
        out.append("")
        out.append(f"- 测试用例：通过 **{n_pass}**，失败 **{n_fail}**，跳过 {n_skip}")
        out.append(f"- 数值比对：通过 **{r_pass}**，失败 **{r_fail}**（共 {len(self.rows)} 项）")
        out.append(
            "- 误差恰好为 0 的项写作「低于分辨率」：表示在 float64 精度下无法区分，"
            "不代表测量没有误差。"
        )
        out.append("")

        if n_fail:
            out.append("## 失败的测试用例")
            out.append("")
            for nodeid, o in sorted(self.outcomes.items()):
                if o == "failed":
                    out.append(f"- `{nodeid}`")
            out.append("")

        out.append("## 数值比对明细")
        out.append("")
        groups: dict[str, list[Row]] = {}
        for r in self.rows:
            groups.setdefault(r.test.split("::")[0], []).append(r)
        for module, rows in groups.items():
            out.append(f"### `{module}`")
            out.append("")
            out.append(
                "| 用例 | 参考值 | 软件值 | 绝对误差 | 相对误差 | 容差 | 单位 | 结果 | 测试条件 |"
            )
            out.append("|---|---|---|---|---|---|---|---|---|")
            for r in rows:
                cond = "; ".join(f"{k}={v}" for k, v in r.conditions.items())
                out.append(
                    f"| {r.case} | {fmt(r.reference)} | {fmt(r.measured)} | {fmt_err(r.abs_err)} | "
                    f"{fmt_err(r.rel_err)} | {fmt(r.tolerance)} | {r.unit} | "
                    f"{'通过' if r.passed else '**失败**'} | {cond} |"
                )
            out.append("")

        out.append("## 全部测试用例")
        out.append("")
        out.append("| 测试 | 结果 |")
        out.append("|---|---|")
        for nodeid, o in sorted(self.outcomes.items()):
            label = {"passed": "通过", "failed": "**失败**", "skipped": "跳过"}.get(o, o)
            out.append(f"| `{nodeid}` | {label} |")
        out.append("")
        path.write_text("\n".join(out), encoding="utf-8")
