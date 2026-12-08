from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

# GUI tests run headless unless DS_GUI_NATIVE=1 (then real windows appear).
if os.environ.get("DS_GUI_NATIVE") != "1":
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from tests.reporting import ReportCollector, Row

ROOT = Path(__file__).resolve().parent.parent
_collector = ReportCollector()


def pytest_addoption(parser):
    parser.addoption(
        "--write-report",
        action="store_true",
        default=False,
        help="write docs/TEST_REPORT.md after the run",
    )


@pytest.fixture(scope="session")
def reference_pdfs():
    """Generate the reference PDFs once per test session; returns {name: Path}."""
    from tests.make_reference import generate

    return generate()


@pytest.fixture
def report_collector():
    return _collector


@pytest.fixture
def record(request):
    """Record (and assert) one numeric comparison against a known truth.

    usage: record("case", reference, measured, tolerance, unit="mm", file=..., page=...)
    """

    def _record(case, reference, measured, tolerance, unit="mm", **conditions):
        row = _collector.add(
            Row(
                test=request.node.nodeid,
                case=str(case),
                reference=float(reference),
                measured=float(measured),
                tolerance=float(tolerance),
                unit=unit,
                conditions=conditions,
            )
        )
        assert row.passed, (
            f"{case}: reference={reference!r} measured={measured!r} "
            f"abs_err={row.abs_err!r} > tolerance={tolerance!r} ({conditions})"
        )
        return row

    return _record


@pytest.hookimpl(trylast=True)
def pytest_runtest_logreport(report):
    if report.when == "call" or (report.when == "setup" and report.outcome != "passed"):
        _collector.outcomes[report.nodeid] = report.outcome


def pytest_sessionfinish(session, exitstatus):
    dump = os.environ.get("DS_REPORT_JSON")
    if dump:  # child run (e.g. other screen scale): hand rows back to the parent
        Path(dump).write_text(
            json.dumps(
                {
                    "rows": [r.__dict__ for r in _collector.rows],
                    "outcomes": _collector.outcomes,
                }
            ),
            encoding="utf-8",
        )
    if session.config.getoption("--write-report"):
        _collector.write(ROOT / "docs" / "TEST_REPORT.md")
