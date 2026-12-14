"""What do published prices say a modified rivet head costs over the stock rivet? (719)

Run: python3 -I research/cost/proxy/proxy.py
sources.csv holds every price used. Proxy 1 pairs a head variant ("variant") with the stock dome or
protruding head ("stock") of the same family, diameter, material and pack at one seller:
  1s  structural blind rivets (Magna-Lok, Monobolt, Stavex, M-Power, P-Power): dome -> countersunk
  1n  standard open-end rivets: dome -> countersunk
  1L  standard open-end rivets: dome -> large or extra-large head
A pair's premium is mean(variant unit prices) / mean(stock unit prices); where two stock lengths
bracket the variant's grip, their mean stands for the stock part (ours). Proxy 2 (offshore listings)
gives no usable pair (placeholder prices, see the notes); proxy 3 found no published figure.
Each group's low / median / high premium is then run through premium.py (import only, 716) for the
10 MW central margin of the one-part special against the T = 2 s limit, at 715's die and the
sourced die.
"""

import csv
import importlib.util
import os
import statistics
import sys
from types import ModuleType

HERE = os.path.dirname(os.path.abspath(__file__))
GROUPS = {
    "1s": "structural, dome -> countersunk",
    "1n": "standard, dome -> countersunk",
    "1L": "standard, dome -> large head",
}


def _load(name: str, path: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


PR = _load("premium", os.path.join(HERE, "..", "premium.py"))

with open(os.path.join(HERE, "sources.csv"), newline="") as _f:
    SOURCES = list(csv.DictReader(_f))


def pairs() -> dict[str, tuple[str, float]]:
    """pair id -> (group, premium = variant / stock unit price)."""
    acc: dict[str, dict[str, list[float]]] = {}
    group: dict[str, str] = {}
    cur: dict[str, set[str]] = {}
    for s in SOURCES:
        if s["role"] not in ("stock", "variant"):
            continue
        for p in s["pair"].split(";"):
            acc.setdefault(p, {"stock": [], "variant": []})[s["role"]].append(
                float(s["unit_price"])
            )
            group[p] = s["proxy"]
            cur.setdefault(p, set()).add(s["currency"])
    out = {}
    for p, a in acc.items():
        assert a["stock"] and a["variant"] and len(cur[p]) == 1, p
        out[p] = (group[p], statistics.fmean(a["variant"]) / statistics.fmean(a["stock"]))
    return out


def spread(g: str) -> tuple[float, float, float, int]:
    """(low, median, high, n) premium of group g; g = "1" for all of proxy 1."""
    r = [v for k, v in pairs().values() if k.startswith(g)]
    return min(r), statistics.median(r), max(r), len(r)


def margin(prem: float, die: float | None = None) -> float:
    """10 MW (60,000 a year) central margin, USD a fastener, of 1p-published at this premium."""
    return float(PR.SP.p_max(2.0) - PR.price("1p-published", PR.V, "central", prem, die))


def report() -> str:
    ps = pairs()
    lim = PR.premium_at_limit("1p-published"), PR.premium_at_limit("1p-published", PR.DIE_SOURCED)
    lines = [
        f"{len(SOURCES)} prices in sources.csv; {len(ps)} same-family head-variant pairs (proxy 1)",
        f"limit at 10 MW central (716): {lim[0]:.2f}x (715 die) / {lim[1]:.2f}x "
        f"(sourced die {PR.DIE_SOURCED:,.0f} USD)",
        "",
        "(1) Premium by pair, variant / stock unit price",
    ]
    for p in sorted(ps, key=lambda k: (ps[k][0], ps[k][1])):
        g, r = ps[p]
        rows = [s for s in SOURCES if p in s["pair"].split(";")]
        ids = ",".join(s["id"] for s in rows)
        lines.append(f"  {p:<4}{g:<4}{r:6.3f}  rows {ids}")
    lines += [
        "",
        "(2) Spread and 10 MW central margin (USD a fastener; limit "
        f"{PR.SP.p_max(2.0):.3f}) at low / median / high",
        f"  {'group':<36}{'n':>3}{'low':>7}{'median':>8}{'high':>7}"
        f"{'margin, 715 die':>27}{'margin, sourced die':>27}",
    ]
    for g, what in [*GROUPS.items(), ("1", "all of proxy 1")]:
        lo, me, hi, n = spread(g)
        m1 = " / ".join(f"{margin(x):+.3f}" for x in (lo, me, hi))
        m2 = " / ".join(f"{margin(x, PR.DIE_SOURCED):+.3f}" for x in (lo, me, hi))
        lines.append(f"  {g + ' ' + what:<36}{n:>3}{lo:7.2f}{me:8.2f}{hi:7.2f}{m1:>27}{m2:>27}")
    under = sum(1 for _, r in ps.values() if r <= lim[0])
    under2 = sum(1 for _, r in ps.values() if r <= lim[1])
    lines.append(
        f"  pairs at or under {lim[0]:.2f}x: {under} of {len(ps)}; "
        f"at or under {lim[1]:.2f}x: {under2} of {len(ps)}"
    )
    return "\n".join(lines) + "\n"


def main() -> int:
    sys.stdout.write(report())
    return 0


if __name__ == "__main__":
    sys.exit(main())
