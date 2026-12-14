"""Tests for premium.py: sources complete, closed forms, the R3 table held, README is the output."""

import copy
import math
import os
import re

import pytest

from research.cost import premium

HERE = os.path.dirname(os.path.abspath(__file__))


def test_sources_complete() -> None:
    assert len(premium.SOURCES) == 11
    for s in premium.SOURCES:
        assert s["kind"] in ("P", "Q") and s["url"].startswith("https://") and s["date_read"]
    assert premium.DIE_SOURCED == 400 + 114 and premium.DIE_LOW == 120 + 28


def test_premium_one_is_715() -> None:
    for r in ("1p-published", "1p-shared"):
        for c in premium.OP.CASES:
            assert premium.price(r, 60_000, c) == pytest.approx(premium.OP.price(r, 60_000, c))
    assert premium.die_at_limit("1p-published") == pytest.approx(premium.OP.die_at_limit())


def test_die_override_matches_inputs(monkeypatch: pytest.MonkeyPatch) -> None:
    rows = copy.deepcopy(premium.OP.OVERRIDES)
    for r in rows:
        if r["term"] == "tooling_usd":
            r["central"] = str(premium.DIE_SOURCED - 1000)  # extra insert stays 1,000
    monkeypatch.setattr(premium.OP, "OVERRIDES", rows)
    got = premium.OP.price("1p-published", 60_000, "central")
    monkeypatch.undo()
    assert got == pytest.approx(premium.price("1p-published", 60_000, die=premium.DIE_SOURCED))


def test_premium_closed_form() -> None:
    stock = premium.SP.COST.rivet_price(premium.SP.PRICES, 60_000)
    base = premium.price("1p-published", 60_000)
    assert premium.price("1p-published", 60_000, prem=2.0) == pytest.approx(base + stock)
    off = premium.price("1p-offshore", 60_000)
    assert off == pytest.approx(base - stock + 0.087)


# R3 held, central: (route, premium) -> (margin at 715's die, at the sourced die)
MARGINS = {
    ("1p-published", 1.0): (+0.029, +0.069),
    ("1p-published", 1.5): (-0.032, +0.008),
    ("1p-published", 2.0): (-0.093, -0.053),
    ("1p-published", 10.0): (-1.069, -1.030),
    ("1p-shared", 1.0): (-0.078, -0.039),
    ("1p-offshore", 1.0): (+0.064, +0.104),
    ("1p-offshore", 2.0): (-0.023, +0.017),
}


def test_r3_table() -> None:
    got = {(r[0], r[1], r[2]): r for r in premium.rows()}
    for (route, p), want in MARGINS.items():
        for d, m in zip((None, premium.DIE_SOURCED), want, strict=True):
            assert round(got[(route, p, d)][4], 3) == m, (route, p, d)
    be = got[("1p-published", 1.0, premium.DIE_SOURCED)][5]
    assert be is not None and math.isclose(be, 22_863, rel_tol=1e-4)
    assert got[("1p-published", 10.0, None)][5] is None
    assert round(premium.premium_at_limit("1p-published"), 2) == 1.24
    assert round(premium.premium_at_limit("1p-published", premium.DIE_SOURCED), 2) == 1.56
    assert round(premium.die_at_limit("1p-published", 1.5)) == pytest.approx(1567, abs=2)


def test_readme_matches_output() -> None:
    with open(os.path.join(HERE, "README.md")) as f:
        readme = f.read()
    block = re.search(r"```\n(R1-R2: .*?)\n```", readme, re.S)
    assert block is not None
    assert block.group(1) + "\n" == premium.report()
