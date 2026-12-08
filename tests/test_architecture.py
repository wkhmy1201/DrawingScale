"""Architecture rules that keep the math trustworthy and the PDF library swappable."""

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FORBIDDEN_IN_CORE = {"PySide6", "pymupdf", "fitz", "shiboken6"}


def _imports(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(a.name.split(".")[0] for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            names.add(node.module.split(".")[0])
    return names


def test_core_imports_no_qt_or_pdf_library():
    for f in (ROOT / "drawingscale" / "core").glob("*.py"):
        bad = _imports(f) & FORBIDDEN_IN_CORE
        assert not bad, f"{f.name} imports {bad}"


def test_only_mupdf_backend_imports_pymupdf():
    allowed = {ROOT / "drawingscale" / "pdf" / "mupdf_backend.py"}
    for f in (ROOT / "drawingscale").rglob("*.py"):
        if f in allowed:
            continue
        bad = _imports(f) & {"pymupdf", "fitz"}
        assert not bad, f"{f.relative_to(ROOT)} imports {bad}; use PdfBackend"


def test_session_and_store_have_no_gui():
    """All scale/measurement rules live in Qt-free modules (tested without a screen)."""
    for name in ("session.py", "store.py"):
        f = ROOT / "drawingscale" / name
        bad = _imports(f) & FORBIDDEN_IN_CORE
        assert not bad, f"{name} imports {bad}"


def test_no_measurement_from_screen_pixels():
    """GUI code must not compute lengths itself: only via session/core (page coordinates)."""
    for f in (ROOT / "drawingscale" / "app").glob("*.py"):
        src = f.read_text(encoding="utf-8")
        for bad in ("compute(", "distance_pt(", "k_mm_per_pt *"):
            assert bad not in src, f"{f.name} contains '{bad}'"
