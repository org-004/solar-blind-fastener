"""Run 721's cases and gate (fast): every footprint's fit, and the match ratio on toy curves."""

from __future__ import annotations

import pytest

from sim import frame_cases as fc
from sim import frame_report as fr


def test_fit() -> None:
    assert fc.fit(fc.SWEEP["bar_l22_across"])["fits"]
    assert not fc.fit(fc.SWEEP_UNRUN["bar_l24_across"])["fits"]  # into the wall's fillet
    for b in fc.SWEEP.values():
        f = fc.fit(b)
        assert f["passes_slot"] and f["stands_above_flange_mm"] <= fc.FREE_ABOVE


def curve(k: float, fy: float, h: float) -> dict[str, list[float]]:
    """Bilinear force-travel curve: stiffness k to fy, then h [N/mm]."""
    us = [0.025 * i for i in range(1, 200)]
    fs = [k * u if k * u < fy else fy + h * (u - fy / k) for u in us]
    return {"u_mm": us, "f_n": fs}


def test_match_ratio() -> None:
    ref = {"curve": curve(8000.0, 1000.0, 1000.0), "peak_n": 3000.0, "limit": "end of travel"}
    same = fr.ratio(ref, ref, 1621.0)
    assert same[0] == pytest.approx(1.0, abs=1e-6) and same[1]
    # Set s at F on ref: (F - 1000) (1/1000 - 1/8000); a candidate yielding later at 1200 N
    # reaches the same set at F + 200 N.
    cand = {"curve": curve(8000.0, 1200.0, 1000.0), "peak_n": 3000.0, "limit": "end of travel"}
    got, exact = fr.ratio(cand, ref, 1621.0)
    assert exact and got == pytest.approx(1821.0 / 1621.0, rel=1e-3)
