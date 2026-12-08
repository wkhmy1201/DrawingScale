"""View transform: page space <-> widget (logical pixel) space. Pure math, no Qt.

Display chain (row vectors):
    view = page . R . S(s) . T(pan)        s = zoom * 96/72  logical px per pt
    device = view . S(dpr)                  (physical pixels, for rendering)
    page = view . (R . S(s) . T(pan))^-1    computed with Affine2D.apply_inverse

R is the page /Rotate transform built in float64 from the unrotated page size.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, replace

from .affine import Affine2D, normalize_rotation, page_rotation, rotated_size
from .units import px_per_pt

MIN_ZOOM = 0.1  # 10 %
MAX_ZOOM = 64.0  # 6400 %

#: Half-width (logical px) of the pointing quantisation. A picked point's
#: 1-sigma uncertainty is this many logical pixels converted to pt at the
#: zoom in force when it was picked. Mouse input is quantised to logical
#: pixels, which are >= render pixels on HiDPI screens, so this is the
#: coarser (conservative) of the two.
PICK_HALF_WIDTH_PX = 0.5


def clamp_zoom(z: float) -> float:
    return min(MAX_ZOOM, max(MIN_ZOOM, float(z)))


@dataclass(frozen=True, slots=True)
class ViewState:
    page_width: float  # unrotated, pt
    page_height: float  # unrotated, pt
    rotation: int = 0
    zoom: float = 1.0
    pan_x: float = 0.0  # logical px
    pan_y: float = 0.0

    def __post_init__(self) -> None:
        object.__setattr__(self, "rotation", normalize_rotation(self.rotation))
        object.__setattr__(self, "zoom", clamp_zoom(self.zoom))
        for name in ("page_width", "page_height", "pan_x", "pan_y"):
            v = float(getattr(self, name))
            if not math.isfinite(v):
                raise ValueError(f"ViewState.{name} must be finite")
            object.__setattr__(self, name, v)
        if self.page_width <= 0 or self.page_height <= 0:
            raise ValueError("page size must be positive")

    # ------------------------------------------------------------------ transforms
    @property
    def scale(self) -> float:
        return px_per_pt(self.zoom)

    @property
    def rotation_transform(self) -> Affine2D:
        return page_rotation(self.rotation, self.page_width, self.page_height)

    @property
    def rotated_size(self) -> tuple[float, float]:
        return rotated_size(self.rotation, self.page_width, self.page_height)

    @property
    def page_to_view(self) -> Affine2D:
        s = self.scale
        return (
            self.rotation_transform.then(Affine2D.scaling(s)).then(
                Affine2D.translation(self.pan_x, self.pan_y)
            )
        )

    def page_to_device(self, dpr: float) -> Affine2D:
        return self.page_to_view.then(Affine2D.scaling(dpr))

    def to_view(self, x: float, y: float) -> tuple[float, float]:
        return self.page_to_view.apply(x, y)

    def to_page(self, vx: float, vy: float) -> tuple[float, float]:
        return self.page_to_view.apply_inverse(vx, vy)

    def device_to_page(self, dx: float, dy: float, dpr: float) -> tuple[float, float]:
        return self.page_to_device(dpr).apply_inverse(dx, dy)

    def render_scale(self, dpr: float) -> float:
        """Device pixels per pt for rendering the ROTATED page."""
        return self.scale * dpr

    @property
    def pick_sigma_pt(self) -> float:
        """1-sigma pointing uncertainty (pt, per axis) for a point picked now."""
        return PICK_HALF_WIDTH_PX / self.scale

    def view_rect_of_page(self) -> tuple[float, float, float, float]:
        """(x, y, w, h) of the displayed page in logical px."""
        wr, hr = self.rotated_size
        s = self.scale
        return (self.pan_x, self.pan_y, wr * s, hr * s)

    # ------------------------------------------------------------------ navigation
    def with_zoom_about(self, vx: float, vy: float, new_zoom: float) -> "ViewState":
        """Change zoom keeping the page point under (vx, vy) fixed."""
        nz = clamp_zoom(new_zoom)
        s0 = self.scale
        qx = (vx - self.pan_x) / s0  # rotated-page pt under the cursor
        qy = (vy - self.pan_y) / s0
        s1 = px_per_pt(nz)
        return replace(self, zoom=nz, pan_x=vx - qx * s1, pan_y=vy - qy * s1)

    def panned(self, dx: float, dy: float) -> "ViewState":
        return replace(self, pan_x=self.pan_x + dx, pan_y=self.pan_y + dy)

    def fitted(self, viewport_w: float, viewport_h: float, margin_px: float = 8.0) -> "ViewState":
        wr, hr = self.rotated_size
        aw = max(1.0, viewport_w - 2 * margin_px)
        ah = max(1.0, viewport_h - 2 * margin_px)
        s = min(aw / wr, ah / hr)
        z = clamp_zoom(s / px_per_pt(1.0))
        s = px_per_pt(z)
        return replace(
            self, zoom=z, pan_x=(viewport_w - wr * s) / 2.0, pan_y=(viewport_h - hr * s) / 2.0
        )

    def clamped(self, viewport_w: float, viewport_h: float, keep_px: float = 48.0) -> "ViewState":
        """Keep at least ``keep_px`` of the page visible (prevents losing the page)."""
        _, _, w, h = self.view_rect_of_page()
        kx = min(keep_px, w)
        ky = min(keep_px, h)
        px = min(max(self.pan_x, kx - w), viewport_w - kx)
        py = min(max(self.pan_y, ky - h), viewport_h - ky)
        if px == self.pan_x and py == self.pan_y:
            return self
        return replace(self, pan_x=px, pan_y=py)
