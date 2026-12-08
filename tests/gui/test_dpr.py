"""Fractional / HiDPI screen scales (125 %, 150 %, 200 %).

Qt fixes the device pixel ratio at start-up, so each scale runs the screen
alignment and end-to-end tests in a child pytest process with
QT_SCALE_FACTOR set; the child's numeric rows are merged into this report.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from tests.reporting import Row

pytestmark = pytest.mark.gui
ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.skipif(os.environ.get("DS_DPR_CHILD") == "1", reason="already inside a DPR child run")
@pytest.mark.parametrize("factor", ["1.25", "1.5", "2"])
def test_other_screen_scales(tmp_path, report_collector, factor):
    out = tmp_path / "rows.json"
    env = dict(os.environ)
    env.update(
        QT_SCALE_FACTOR=factor,
        QT_QPA_PLATFORM=env.get("QT_QPA_PLATFORM", "offscreen"),
        DS_REPORT_JSON=str(out),
        DS_DPR_CHILD="1",
    )
    cmd = [
        sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
        "tests/gui/test_viewer.py::test_screen_alignment_and_pick",
        "tests/gui/test_app.py::test_e2e_measure_marks",
        "tests/gui/test_app.py::test_e2e_calibrate_113100_measure_69600_8700",
        "tests/gui/test_app.py::test_shift_locks_on_screen_axis",
    ]
    proc = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True, timeout=900)
    data = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {"rows": [], "outcomes": {}}
    for d in data["rows"]:
        row = Row(**d)
        row.test = f"[QT_SCALE_FACTOR={factor}] {row.test}"
        report_collector.add(row)
    for nodeid, o in data["outcomes"].items():
        report_collector.outcomes[f"[QT_SCALE_FACTOR={factor}] {nodeid}"] = o
    assert proc.returncode == 0, proc.stdout[-4000:] + proc.stderr[-2000:]
    assert data["rows"], "child run recorded no comparisons"
    dprs = {r["conditions"].get("dpr") for r in data["rows"] if "dpr" in r["conditions"]}
    assert dprs == {float(factor)}, dprs
