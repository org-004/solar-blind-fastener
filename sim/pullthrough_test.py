"""Slow test: the published-test check (ETA-13/0255 BULB-TITE 6.3 pull-out) still reproduces."""

from __future__ import annotations

from dataclasses import replace

import pytest

from sim.cases import ETA_BASE, ETA_BT63_A
from sim.pullthrough import solve


@pytest.mark.slow
def test_eta_pull_out_at_0p7_mm_within_10_percent() -> None:
    o = solve(replace(ETA_BASE, name="eta07", t=0.7, bulb_d=8.0))
    published = ETA_BT63_A[0.7] * 1000.0
    assert abs(o.peak_n / published - 1) < 0.10, (o.peak_n, o.limit)  # +8 % at commit
