"""Tests of the locating error budget: its sums, its free play, its force law, and the README."""

import math
import random
from pathlib import Path

from research.locating import budget


def test_worst_case_is_the_sum_of_weighted_half_ranges() -> None:
    terms, params = budget.load()
    halves = budget.half_ranges(terms, params, "vision", "yaw_deg")
    expected = sum(t.weights["vision"] * t.yaw_deg for t in terms)
    assert math.isclose(sum(h for h, _ in halves), expected)


def test_percentiles_are_ordered() -> None:
    terms, params = budget.load()
    for s in budget.budget(terms, params).values():
        assert 0.0 < s.mc95 < s.mc99 <= s.worst
        assert s.rss95 < s.rss99


def test_single_uniform_term_matches_closed_form() -> None:
    s = budget.combine([(1.0, "uniform")], random.Random(1))
    assert abs(s.mc95 - 0.95) < 0.01
    assert abs(s.mc99 - 0.99) < 0.01


def test_free_play_of_m6() -> None:
    _, params = budget.load()
    lateral, along = budget.free_play(params, "M6")
    assert math.isclose(lateral, 0.5 + 0.3)
    assert math.isclose(along, 2.0 + 0.3)


def test_insertion_force_law() -> None:
    assert math.isclose(budget.insertion_force(10.0, 45.0, 0.0), 10.0)
    assert budget.insertion_force(10.0, 80.0, 0.5) == math.inf


def test_readme_quotes_the_printed_tables() -> None:
    terms, params = budget.load()
    readme = (Path(budget.__file__).parent / "README.md").read_text()
    for line in budget.report(terms, params):
        assert line in readme, line
