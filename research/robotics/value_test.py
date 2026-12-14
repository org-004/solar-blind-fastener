"""Tests for value.py: cases ordered, break-even consistent, README figures are the output."""

import math
import os
import re

from research.robotics import value

HERE = os.path.dirname(os.path.abspath(__file__))


def test_cases_ordered_low_to_high() -> None:
    m = value.model()
    rows = [
        [m.crew_usd_w(c) for c in value.CASES],
        [m.robot_with_people(c)[0] for c in value.CASES],
        *([m.robot_alone(c, t)[0] for c in value.CASES] for t in value.T_S),
    ]
    for low, central, high in rows:
        assert 0 < low <= central <= high


def test_break_even_t_makes_b_equal_c() -> None:
    m = value.model()
    for c in value.CASES:
        t = m.break_even_t(c)
        assert math.isclose(m.robot_alone(c, t)[0], m.robot_with_people(c)[0])


def test_second_arm_hides_fastening_up_to_hidden_t() -> None:
    m = value.model()
    for c in value.CASES:
        t = m.hidden_t(c)
        assert math.isclose(m.robot_alone(c, t, True)[0], m.robot_alone(c, 0.0, True)[0])
        assert m.robot_alone(c, t + 1, True)[0] > m.robot_alone(c, t, True)[0]


def test_readme_matches_output() -> None:
    with open(os.path.join(HERE, "README.md")) as f:
        readme = f.read()
    block = re.search(r"```\n(Module installation cost.*?)\n```", readme, re.S)
    assert block is not None
    assert block.group(1) + "\n" == value.report(value.model())
