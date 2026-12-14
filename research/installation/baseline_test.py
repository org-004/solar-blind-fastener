"""Tests for baseline.py: the README's figures are the script's output on data.csv."""

import importlib.util
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("baseline", os.path.join(HERE, "baseline.py"))
assert _spec is not None and _spec.loader is not None
baseline = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(baseline)


def test_every_method_has_low_central_high_in_order() -> None:
    data = baseline.load(os.path.join(HERE, "data.csv"))
    for m in baseline.METHODS:
        low, central, high = (baseline.fastening(data, m, c)[2] for c in baseline.CASES)
        assert 0 < low <= central <= high


def test_readme_matches_output() -> None:
    data = baseline.load(os.path.join(HERE, "data.csv"))
    with open(os.path.join(HERE, "README.md")) as f:
        readme = f.read()
    block = re.search(r"```\n(Module-fastening cost.*?)\n```", readme, re.S)
    assert block is not None
    assert block.group(1) + "\n" == baseline.report(data)
