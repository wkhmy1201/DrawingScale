"""Background tile renderer with an LRU cache.

Tiles live in ROTATED-page device space at a given render scale (device px per
pt). Tile (tx, ty) covers device pixels [tx*T, (tx+1)*T) x [ty*T, (ty+1)*T);
the image returned by the backend carries the integer origin it actually
rendered, which is what the viewer uses to place it.

Rendering happens on one worker thread that owns its OWN PdfDocument (PyMuPDF
is not thread-safe). Newer requests replace older pending ones, so scrolling
quickly never builds up a backlog.
"""

from __future__ import annotations

import math
import threading
from collections import OrderedDict
from dataclasses import dataclass
from typing import Callable

from .backend import PdfBackend, RenderedImage

TILE_PX = 512


@dataclass(frozen=True, slots=True)
class TileKey:
    page: int
    scale: float  # device px per pt
    tx: int
    ty: int

    def clip(self) -> tuple[float, float, float, float]:
        t = TILE_PX
        s = self.scale
        return (self.tx * t / s, self.ty * t / s, (self.tx + 1) * t / s, (self.ty + 1) * t / s)


def tiles_for_view(
    page: int,
    scale: float,
    page_w_dev: float,
    page_h_dev: float,
    view_x0_dev: float,
    view_y0_dev: float,
    view_x1_dev: float,
    view_y1_dev: float,
) -> list[TileKey]:
    """Tiles intersecting the visible device rectangle (page-relative device px)."""
    x0 = max(0.0, view_x0_dev)
    y0 = max(0.0, view_y0_dev)
    x1 = min(page_w_dev, view_x1_dev)
    y1 = min(page_h_dev, view_y1_dev)
    if x1 <= x0 or y1 <= y0:
        return []
    t = TILE_PX
    keys = []
    for ty in range(int(math.floor(y0 / t)), int(math.ceil(y1 / t))):
        for tx in range(int(math.floor(x0 / t)), int(math.ceil(x1 / t))):
            keys.append(TileKey(page, scale, tx, ty))
    return keys


class TileRenderer:
    def __init__(
        self,
        backend: PdfBackend,
        path,
        on_ready: Callable[[TileKey], None] | None = None,
        cache_bytes: int = 512 * 1024 * 1024,
    ) -> None:
        self._backend = backend
        self._path = path
        self._on_ready = on_ready
        self._cache: OrderedDict[TileKey, RenderedImage] = OrderedDict()
        self._cache_bytes = 0
        self._cache_limit = cache_bytes
        self._pending: list[TileKey] = []
        self._lock = threading.Lock()
        self._cv = threading.Condition(self._lock)
        self._stop = False
        self._error: Exception | None = None
        self._thread = threading.Thread(target=self._run, name="TileRenderer", daemon=True)
        self._thread.start()

    # ------------------------------------------------------------------ public API
    def get(self, key: TileKey) -> RenderedImage | None:
        with self._lock:
            img = self._cache.get(key)
            if img is not None:
                self._cache.move_to_end(key)
            return img

    def request(self, keys: list[TileKey]) -> None:
        """Replace the pending queue with ``keys`` (already-cached ones are skipped)."""
        with self._cv:
            self._pending = [k for k in keys if k not in self._cache]
            self._cv.notify()

    def pending_count(self) -> int:
        with self._lock:
            return len(self._pending)

    def wait_idle(self, timeout: float = 30.0) -> bool:
        """Block until nothing is pending (tests / offline use)."""
        import time

        end = time.monotonic() + timeout
        while time.monotonic() < end:
            with self._lock:
                if not self._pending and not self._busy:
                    return True
            time.sleep(0.005)
        return False

    @property
    def error(self) -> Exception | None:
        return self._error

    def close(self) -> None:
        with self._cv:
            self._stop = True
            self._cv.notify()
        self._thread.join(timeout=5)

    # ------------------------------------------------------------------ worker
    _busy = False

    def _run(self) -> None:
        try:
            doc = self._backend.open(self._path, compute_hash=False)
        except Exception as e:  # pragma: no cover - reported to UI
            self._error = e
            return
        try:
            while True:
                with self._cv:
                    while not self._pending and not self._stop:
                        self._cv.wait()
                    if self._stop:
                        return
                    key = self._pending.pop(0)
                    if key in self._cache:
                        continue
                    self._busy = True
                try:
                    img = doc.render(key.page, key.scale, key.clip())
                except Exception as e:  # pragma: no cover
                    self._error = e
                    with self._lock:
                        self._busy = False
                    continue
                with self._lock:
                    self._cache[key] = img
                    self._cache_bytes += len(img.samples)
                    while self._cache_bytes > self._cache_limit and len(self._cache) > 1:
                        _, old = self._cache.popitem(last=False)
                        self._cache_bytes -= len(old.samples)
                    self._busy = False
                if self._on_ready is not None:
                    self._on_ready(key)
        finally:
            doc.close()
