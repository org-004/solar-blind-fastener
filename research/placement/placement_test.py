"""Tests for placement.py: cases ordered, capture shares sane, README figures are the output."""

import math
import os
import re

from research.placement import placement

HERE = os.path.dirname(os.path.abspath(__file__))


def test_cases_ordered_low_to_high() -> None:
    m = placement.model()
    rows = [[m.align_usd_w(k, c) for c in placement.CASES] for k in ("crew", "vision", "blind")]
    rows += [[m.saving(k, cap, c) for c in placement.CASES] for _, k, cap in placement.CAPTURES]
    for low, central, high in rows:
        assert 0 < low <= central <= high


def test_capture_share_grows_with_capture_and_matches_p99() -> None:
    m = placement.model()
    for key in ("crew", "vision", "blind"):
        shares = [m.captured(key, c) for c in (1.0, 5.0, 15.0, 20.0, 50.0)]
        assert shares == sorted(shares)
        assert shares[0] > 0 and shares[-1] <= 1
    assert math.isclose(placement.inside(4.49, 4.49), 0.99, abs_tol=1e-4)


def test_aligning_is_below_the_published_rate_gap() -> None:
    m = placement.model()
    for c in placement.CASES:
        assert m.align_usd_w("crew", c) < m.gap_usd_w(c)


def test_readme_matches_output() -> None:
    with open(os.path.join(HERE, "README.md")) as f:
        readme = f.read()
    block = re.search(r"```\n(Crew placing a module.*?)\n```", readme, re.S)
    assert block is not None
    assert block.group(1) + "\n" == placement.report(placement.model())
