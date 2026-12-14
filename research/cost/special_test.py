"""Tests for special.py: inputs resolve, closed form, R2/R3 figures held, README is the output."""

import math
import os
import re

from research.cost import special

HERE = os.path.dirname(os.path.abspath(__file__))


def test_overrides_name_real_inputs_and_sources() -> None:
    ids = {s["id"] for s in special.SOURCES}
    for r in special.OVERRIDES:
        assert (r["component"], r["term"]) in special.INP
        assert float(r["low"]) <= float(r["central"]) <= float(r["high"])
        for sid in r["source"].split():
            assert sid == "ours" or sid in ids, sid


def test_every_source_has_kind_source_and_date() -> None:
    for s in special.SOURCES:
        assert s["kind"] in ("P", "Q", "E")
        assert s["source"] and s["url"].startswith("https://") and s["date_read"] == "2026-12-14"


def test_published_route_closed_form() -> None:
    v, inp = 60_000, special.INP
    body_tool, body_setup_h, die = 5000.0, 2.0, 30000.0
    a = inp[("all", "amort_years")]["central"]
    runs = inp[("all", "runs_per_year")]["central"]
    stamped = special.COST.component_cost(inp, "stamped", v, "central")
    stamped["tooling"] += (die - inp[("stamped", "tooling_usd")]["central"]) / (a * v)
    extra = body_tool / (a * v) + runs * body_setup_h * inp[("body", "usd_h1")]["central"] / v
    want = special.COST.rivet_price(special.PRICES, v) + (sum(stamped.values()) + extra) * 1.3
    assert math.isclose(special.price("published", v, "central"), want)


def test_r2_r3_figures() -> None:
    assert round(special.p_max(2.0), 3) == 0.215
    be = {(r, c): special.break_even(r, c, 2.0) for r in special.ROUTES for c in special.CASES}
    assert be[("shared", "central")] is not None
    assert 1.0e6 < be[("shared", "central")] < 1.2e6  # 1,089,845 (177 MW)
    assert be[("published", "central")] is not None
    assert 2.0e5 < be[("published", "central")] < 2.2e5  # 207,742 (34 MW)
    assert be[("published", "low")] is not None
    assert 1.1e5 < be[("published", "low")] < 1.3e5  # 119,223 (19 MW)
    assert special.break_even("shared", "low", 5.0) is None
    # R3: no route or case gets under the limit at 60,000 a year; the closest misses by ~0.10 USD
    margins = [
        special.p_max(2.0) - special.price(r, 60_000, c)
        for r in special.ROUTES
        for c in special.CASES
    ]
    assert max(margins) < 0
    assert math.isclose(max(margins), -0.097, abs_tol=0.0015)


def test_readme_matches_output() -> None:
    with open(os.path.join(HERE, "README.md")) as f:
        readme = f.read()
    block = re.search(r"```\n(R1: .*?)\n```", readme, re.S)
    assert block is not None
    assert block.group(1) + "\n" == special.report()
