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
