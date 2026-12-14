"""Tests for cost.py: inputs complete and ordered, closed-form checks, README is the output."""

import math
import os
import re

from research.cost import cost

HERE = os.path.dirname(os.path.abspath(__file__))
INP = cost.load_inputs(os.path.join(HERE, "inputs.csv"))
PRICES = cost.load_prices(os.path.join(HERE, "prices.csv"))


def test_every_component_has_every_term() -> None:
    comps = {c for p in cost.PARTS.values() for c in p}
    for comp in comps:
        for term in cost.COMPONENT_TERMS:
            assert (comp, term) in INP, (comp, term)


def test_cost_falls_with_volume_and_cases_ordered() -> None:
    for part in cost.PARTS:
        for v in cost.VOLUMES:
            low, central, high = (cost.part_cost(INP, part, v, c) for c in cost.CASES)
            assert 0 < low <= central <= high
        by_v = [cost.part_cost(INP, part, v, "central") for v in cost.VOLUMES]
        assert by_v[0] >= by_v[1] >= by_v[2]


def test_tooling_closed_form() -> None:
    got = cost.component_cost(INP, "pin", 60_000, "central")["tooling"]
    assert math.isclose(got, 12000 / (3 * 60_000) + 1.0 / 1000)


def test_slope_reproduces_a_single_group() -> None:
    rows = [r for r in PRICES if r["group"] == "maglok_steel_long"]
    assert len(rows) == 3
    b = cost.slope(rows, "blind")
    assert 0.1 < b < 0.3


def test_fit_at_anchor_is_list_price() -> None:
    ref = next(r for r in PRICES if r["role"] == "ref_rivet")
    assert math.isclose(cost.rivet_price(PRICES, float(ref["pack_qty"])), cost.each(ref))


def test_break_even_price_saves_nothing() -> None:
    be = cost.BreakEven()
    for mode in ("crew", "robot"):
        for c in cost.CASES:
            for t in cost.T_S:
                assert abs(be.saving(mode, be.p_max(mode, t, c), t, c)) < 1e-12


def test_robot_time_value_matches_705() -> None:
    be = cost.BreakEven()
    t = be.m.break_even_t("central")
    assert abs(be.time_value("robot", t, "central")) < 1e-12


def test_readme_matches_output() -> None:
    with open(os.path.join(HERE, "README.md")) as f:
        readme = f.read()
    block = re.search(r"```\n(\(1\) Published price.*?)\n```", readme, re.S)
    assert block is not None
    assert block.group(1) + "\n" == cost.report(INP, PRICES)
