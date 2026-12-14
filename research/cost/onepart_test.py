"""Tests for onepart.py: inputs sourced, closed form, the R3 table held, README is the output."""

import math
import os
import re

from research.cost import onepart

HERE = os.path.dirname(os.path.abspath(__file__))


def test_overrides_name_real_inputs_and_sources() -> None:
    ids = {s["id"] for s in onepart.SP.SOURCES}
    for r in onepart.OVERRIDES:
        key = (r["component"], r["term"].replace("extra_", ""))
        assert key in onepart.SP.INP, key
        assert float(r["low"]) <= float(r["central"]) <= float(r["high"])
        for sid in r["source"].split():
            assert sid == "ours" or sid in ids, sid


def test_one_part_published_closed_form() -> None:
    v, inp = 60_000, onepart.SP.INP
    a = inp[("all", "amort_years")]["central"]
    runs = inp[("all", "runs_per_year")]["central"]
    die, setup_h = 5000.0 + 1000.0, 2.0
    extra = die / (a * v) + runs * setup_h * inp[("body", "usd_h1")]["central"] / v
    want = onepart.COST.rivet_price(onepart.SP.PRICES, v) + extra * 1.3
    assert math.isclose(onepart.price("1p-published", v, "central"), want)


def test_one_part_drops_the_stamped_part() -> None:
    for c in onepart.CASES:
        assert onepart.price("1p-shared", 60_000, c) < onepart.price("shared", 60_000, c)
        assert onepart.price("1p-published", 60_000, c) < onepart.price("published", 60_000, c)
    # bias never touches a published stock price
    assert (
        onepart.terms("published", 60_000, "low", "B2")["stock rivet"]
        == onepart.terms("published", 60_000, "low")["stock rivet"]
    )


# R3 held: (route, bias) -> margin at 60,000 against 0.215 USD, low / central / high
MARGINS = {
    ("published", "none"): (-0.097, -0.253, -0.651),
    ("1p-shared", "none"): (-0.007, -0.078, -0.561),
    ("1p-shared", "B1"): (+0.145, +0.110, -0.063),
    ("1p-published", "none"): (+0.082, +0.029, -0.308),
    ("1p-published", "B1"): (+0.085, +0.050, -0.124),
    ("1p-published", "B2"): (+0.084, +0.044, -0.174),
}
BREAK_EVEN_2S = {  # fasteners a year, T = 2 s, no bias, low / central / high
    "1p-shared": (66_390, 139_442, 994_498),
    "1p-published": (13_740, 45_137, 218_457),
}


def test_r3_table() -> None:
    assert round(onepart.SP.p_max(2.0), 3) == 0.215
    assert onepart.K == 0.0 and round(onepart.S, 3) == 0.273
    rows = {(r[0], r[1], r[2]): r for r in onepart.r3_rows()}
    assert len(rows) == 5 * 3 * 3
    for (route, bias), want in MARGINS.items():
        for c, m in zip(onepart.CASES, want, strict=True):
            assert round(rows[(route, bias, c)][4], 3) == m, (route, bias, c)
    for route, want_be in BREAK_EVEN_2S.items():
        for c, n in zip(onepart.CASES, want_be, strict=True):
            got = rows[(route, "none", c)][5]
            assert got is not None and math.isclose(got, n, rel_tol=1e-4), (route, c, got)
    assert onepart.best_route() == "1p-published"
    assert 9_900 < onepart.die_at_limit() < 10_100  # 10,014 USD


def test_readme_matches_output() -> None:
    with open(os.path.join(HERE, "README.md")) as f:
        readme = f.read()
    block = re.search(r"```\n(One-part routes .*?)\n```", readme, re.S)
    assert block is not None
    assert block.group(1) + "\n" == onepart.report()
