"""Display text: rounding, ± formatting, scale text, Shift axis lock."""

from __future__ import annotations

import math

import pytest

from drawingscale.core.calibration import ReferenceLine, make_known_distance, make_nominal, verify_nominal
from drawingscale.core.measure import Quantity, axis_locked, display_components
from drawingscale.core.model import PagePoint
from drawingscale.core.present import (
    derived_scale_message,
    paper_size_text,
    percent_text,
    quantity_text,
    scale_n_text,
    tolerance_text,
)
from drawingscale.core.units import GROUP_SEP, PT_TO_MM

NB = GROUP_SEP


def test_quantity_text_uses_uncertainty_for_decimals():
    # sigma 18.729083 -> U 37.458166 -> 1 significant figure -> tens
    assert quantity_text(Quantity(113100.0, 18.729083)) == f"113{NB}100 ± 40 mm"
    # U = 0.187 -> 2 sig figs -> 0.19 ; value to 2 decimals
    assert quantity_text(Quantity(294.4, 0.0935)) == "294.40 ± 0.19 mm"
    # uncertainty is rounded UP, never understated
    assert quantity_text(Quantity(10.0, 0.1201)) == "10.00 ± 0.25 mm"  # U=0.2402
    assert quantity_text(Quantity(10.0, 0.1501)) == "10.0 ± 0.4 mm"  # U=0.3002, 1 sig fig


def test_quantity_text_user_limit_only_reduces_decimals():
    q = Quantity(294.4049, 0.0935)
    assert quantity_text(q, user_max=1) == "294.4 ± 0.2 mm"
    assert quantity_text(q, user_max=6) == "294.40 ± 0.19 mm"  # cannot add digits


def test_quantity_text_exact_and_missing():
    assert quantity_text(None) == "—"
    assert quantity_text(Quantity(12.3456, 0.0)) == "12.346 mm"


def test_scale_and_percent_text():
    assert scale_n_text(250.0) == "1:250"
    assert scale_n_text(None) == "—"
    assert scale_n_text(200.03, 1e-4) == "1:200.03"
    assert scale_n_text(200.03, 1e-3) == "1:200"
    assert percent_text(1.0) == "+100.0%"
    assert percent_text(-0.0123) == "-1.2%"
    assert percent_text(0.0) == "+0.0%"


def test_paper_size_text_names_iso_size():
    assert paper_size_text(841.0, 594.0) == "841.0 × 594.0 mm（A1）"
    assert paper_size_text(600.0, 400.0) == "600.0 × 400.0 mm"


def test_tolerance_text():
    assert "✔" in tolerance_text(0.249, 0.3)
    assert "✘" in tolerance_text(0.374, 0.3)


def test_derived_scale_message_for_reduced_print():
    # A 1:100 drawing printed at 50 %: 8700 mm measures 43.5 mm on paper
    l_pt = 43.5 / PT_TO_MM
    ref = ReferenceLine(PagePoint(0, 0, 0.1), PagePoint(l_pt, 0, 0.1), 8700.0)
    cal = make_known_distance(ref, nominal_n=100.0)
    msg = derived_scale_message(cal)
    assert msg.startswith("推算比例 1:200")
    assert "与图签标注 1:100 相差 +100.0%" in msg
    assert "⚠" in msg


def test_derived_scale_message_for_check():
    l_pt = 34.8 / PT_TO_MM  # 8700 mm at 1:250
    ref = ReferenceLine(PagePoint(0, 0, 0.1), PagePoint(l_pt, 0, 0.1), 8700.0)
    ok = verify_nominal(make_nominal(250), ref)
    assert "✔ 核对通过" in derived_scale_message(ok)
    bad = verify_nominal(make_nominal(100), ref)
    assert "✘ 核对未通过" in derived_scale_message(bad)
    assert "+150.0%" in derived_scale_message(bad)


@pytest.mark.parametrize("rot", [0, 90, 180, 270])
@pytest.mark.parametrize("angle", [3.0, 40.0, 50.0, 95.0, 181.0, 268.0, 359.0])
def test_axis_lock_is_exact_on_screen(rot, angle):
    a = PagePoint(123.456, 789.012, 0.1)
    t = math.radians(angle)
    bx, by = a.x + 300.0 * math.cos(t), a.y + 300.0 * math.sin(t)
    lx, ly = axis_locked(a, bx, by, rot)
    dx, dy = display_components(a, PagePoint(lx, ly), rot)
    assert dx == 0.0 or dy == 0.0
    # the free component is unchanged (dominant one kept)
    full = display_components(a, PagePoint(bx, by), rot)
    assert max(dx, dy) == pytest.approx(max(full), rel=1e-15, abs=1e-12)
