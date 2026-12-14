"""The verdict README's figures match the output of cost.py (707), catalogue.py (709), bias.py."""

import re
import subprocess
import sys
from functools import cache
from pathlib import Path

HERE = Path(__file__).parent
RESEARCH = HERE.parent


@cache
def _run(*path: str) -> str:
    out = subprocess.run(
        [sys.executable, "-I", str(RESEARCH.joinpath(*path))],
        capture_output=True,
        text=True,
        check=True,
    )
    return out.stdout


def _readme() -> str:
    return (HERE / "README.md").read_text()


def test_break_even_volume() -> None:
    out = _run("cost", "cost.py")
    block = out.split("Volume a year at which the central price meets the largest P")[1]
    row = next(line for line in block.splitlines() if line.startswith("robot, T = 2 s"))
    volume = row.split()[-1]  # last column: against the lockbolt fitted at 1M
    assert volume == "2,299,100"
    assert f"**{volume} fasteners a year" in _readme()
    assert f"{int(volume.replace(',', '')) / 4 * 650 / 1e6:.0f} MW" == "374 MW"


def test_custom_part_price() -> None:
    m = re.search(
        r"price from a contract maker, central (\d\.\d+) USD \(low-cost case (\d\.\d+)\)",
        _run("cost", "cost.py"),
    )
    assert m is not None
    assert (m[1], m[2]) == ("0.967", "0.228")
    assert f"**{m[1]} USD** bought (low case {m[2]})" in _readme()


def test_catalogue_zero_of_thirty_and_cheapest_bonding_pair() -> None:
    out = _run("catalogue", "catalogue.py")
    m = re.search(r"Pairs passing every gate: (\d+ of \d+)", out)
    assert m is not None and m[1] == "0 of 30"
    assert f"**{m[1]}**" in _readme()
    prices: dict[str, float] = {}
    for line in out.split("Price: margin")[1].split("Gates:")[0].splitlines():
        p = re.match(r"(\w+ \+ \w+)\s+(\d\.\d{3})\s", line)
        if p:
            prices[p[1]] = float(p[2])
    bonds = set()
    for line in out.split("Gates:")[1].splitlines():
        g = re.match(r"(\w+ \+ \w+)\s+\S+\s+\S+\s+\S+\s+\S+\s+(yes|no)\s", line)
        if g and g[2] == "yes":
            bonds.add(g[1])
    assert len(prices) == 30 and bonds
    cheapest = min(prices[p] for p in bonds)
    assert f"{cheapest:.3f}" == "0.148"
    assert "**0.148 USD**" in _readme()


def test_bias_volumes() -> None:
    out = _run("verdict", "bias.py")
    readme = _readme()
    for label, quoted in (
        ("low case", "65,243"),
        ("central case", "2,299,100"),
        ("break-even, machine + setup x k", "195,494"),
        ("break-even, every item x s", "77,800"),
    ):
        row = next(line for line in out.splitlines() if line.startswith(label))
        assert row.split()[len(label.split())] == quoted, row
        assert quoted in readme
    assert "no k >= 0 on machine + setup reaches the published price" in out
