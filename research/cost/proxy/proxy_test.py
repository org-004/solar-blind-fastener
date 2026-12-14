"""Tests for proxy.py: prices sourced, ratios trace to sources.csv, margins match premium.py."""

import os
import re
import statistics

import pytest

from research.cost.proxy import proxy

HERE = os.path.dirname(os.path.abspath(__file__))


def test_sources_complete() -> None:
    ids = [s["id"] for s in proxy.SOURCES]
    assert len(ids) == len(set(ids))
    for s in proxy.SOURCES:
        assert s["url"].startswith("https://") and s["date_read"] == "2026-12-14", s["id"]
        assert s["kind"] in ("published", "ours") and s["currency"] in ("GBP", "USD")
        if re.fullmatch(r"[0-9.]+", s["list_price"]):
            u = float(s["list_price"]) / float(s["list_per"])
            assert float(s["unit_price"]) == pytest.approx(u, abs=5e-6), s["id"]


def test_three_or_more_pairs_per_group() -> None:
    ps = proxy.pairs()
    for g in proxy.GROUPS:
        assert sum(1 for k, _ in ps.values() if k == g) >= 3


def test_pair_closed_form() -> None:
    _, s1 = proxy.pairs()["S1"]  # Magna-Lok: MGL100-R8-8 over mean(MGLP-R8-6, MGLP-R8-10)
    assert s1 == pytest.approx(0.3652 / statistics.fmean([0.3291, 0.4100]))
    _, l1 = proxy.pairs()["L1"]  # steel 4.8 x 20, pack 250: large head over dome
    assert l1 == pytest.approx(3.23 / 2.31)


def test_margin_matches_premium() -> None:
    pr = proxy.PR
    assert proxy.margin(1.0) == pytest.approx(
        pr.SP.p_max(2.0) - pr.OP.price("1p-published", 60_000, "central")
    )
    for die in (None, pr.DIE_SOURCED):
        assert proxy.margin(pr.premium_at_limit("1p-published", die), die) == pytest.approx(0.0)


def test_readme_holds_the_output() -> None:
    with open(os.path.join(HERE, "README.md")) as f:
        text = f.read()
    assert proxy.report() in text
