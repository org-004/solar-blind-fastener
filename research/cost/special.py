"""What a maker would charge for a special blind fastener, with sourced tooling and setup (714).

Run: python3 -I research/cost/special.py
Reads specials.csv (R1: every sourced figure for making a special or modified blind fastener)
and special_inputs.csv (which of cost.py's tooling and setup inputs those figures replace, by
route), and reruns the verdict's break-even (711) for the candidate (blind rivet + stamped
locating feature):
the volume a year at which its price meets the largest price that still saves against a lockbolt
bought at 1,000,000 (robot alone, T = 2 s and 5 s), in fasteners and MW a year (4 a 650 W module).
Routes: "new" is cost.py's candidate with every tool new; "shared" is a special from a maker that
already runs a similar rivet (own die set for the changed head and grip, stamped die; stock mandrel
and assembly line); "published" prices the rivet at Magna-Lok's published volume fit (cost.py) and
adds only the special's own tooling and setup plus the stamped feature (it avoids cost.py's machine
and setup bias, 711). Cases low / central / high vary only the R1 figures; every other cost.py
input stays at its central value.
"""

import copy
import csv
import importlib.util
import os
import sys
from collections.abc import Callable
from types import ModuleType

HERE = os.path.dirname(os.path.abspath(__file__))
CASES = ("low", "central", "high")
ROUTES = ("new", "shared", "published")
T_S = (2.0, 5.0)
Q_LB = 1_000_000  # lockbolt bought at volume
V_10MW = 60_000  # fasteners a year at 10 MW
W_MODULE = 650.0
PER_MODULE = 4
TOOL_SETUP = ("tooling", "setup")


def _load(name: str, *path: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, *path))
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


COST = _load("cost", "cost.py")
INP = COST.load_inputs(os.path.join(HERE, "inputs.csv"))
PRICES = COST.load_prices(os.path.join(HERE, "prices.csv"))


def load_csv(name: str) -> list[dict[str, str]]:
    with open(os.path.join(HERE, name), newline="") as f:
        return list(csv.DictReader(f))


SOURCES = load_csv("specials.csv")
OVERRIDES = load_csv("special_inputs.csv")


def inputs_for(route: str, case: str) -> dict[tuple[str, str], dict[str, float]]:
    """cost.py's inputs with the route's R1 figures for `case` put in the central column."""
    inp: dict[tuple[str, str], dict[str, float]] = copy.deepcopy(INP)
    ovr = "shared" if route == "published" else route
    for r in OVERRIDES:
        if r["route"] == ovr:
            inp[(r["component"], r["term"])]["central"] = float(r[case])
    return inp


def items(route: str, volume: float, case: str) -> dict[str, float]:
    """USD a piece by item before markup; 'stock rivet' is the published price (with markup)."""
    inp = inputs_for(route, case)
    if route != "published":
        return dict(COST.part_items(inp, COST.CANDIDATE, volume, "central"))
    out = dict(COST.component_cost(inp, "stamped", volume, "central"))
    body = COST.component_cost(inp, "body", volume, "central")
    for k in TOOL_SETUP:
        out[k] += body[k] - inp[("body", "wear_usd_k")]["central"] / 1000 * (k == "tooling")
    out["stock rivet"] = float(COST.rivet_price(PRICES, volume))
    return out


def markup() -> float:
    return float(INP[("all", "markup")]["central"])


def price(route: str, volume: float, case: str) -> float:
    it = items(route, volume, case)
    stock = it.pop("stock rivet", 0.0)
    return stock + sum(it.values()) * (1 + markup())


def tool_setup_share(route: str, volume: float, case: str) -> float:
    it = items(route, volume, case)
    return sum(it[k] for k in TOOL_SETUP) * (1 + markup()) / price(route, volume, case)


def volume_needed(f: Callable[[float], float], p_max: float) -> float | None:
    """Smallest volume a year (1e4..cost.V_MAX) at which f(volume) <= p_max; None if never."""
    lo, hi = 1e4, float(COST.V_MAX)
    if f(hi) > p_max:
        return None
    if f(lo) <= p_max:
        return lo
    for _ in range(60):
        mid = (lo * hi) ** 0.5
        lo, hi = (mid, hi) if f(mid) > p_max else (lo, mid)
    return hi


def p_max(t: float) -> float:
    lb = float(COST.lockbolt_price(PRICES, Q_LB))
    return float(COST.BreakEven().p_max("robot", t, "central", lb))


def break_even(route: str, case: str, t: float) -> float | None:
    return volume_needed(lambda v: price(route, v, case), p_max(t))


def mw(v: float | None) -> str:
    return "never" if v is None else f"{v / PER_MODULE * W_MODULE / 1e6:,.0f}"


def fmt(v: float | None) -> str:
    return "never" if v is None else f"{v:,.0f}"


def base(v: float) -> float:
    return float(COST.part_price(INP, COST.CANDIDATE, v, "central"))


def report() -> str:
    kinds = {k: sum(1 for s in SOURCES if s["kind"] == k) for k in ("P", "Q", "E")}
    pm = {t: p_max(t) for t in T_S}
    lines = [
        f"R1: {len(SOURCES)} sourced figures (P {kinds['P']}, Q {kinds['Q']}, E {kinds['E']}) "
        "in specials.csv; replaced inputs in special_inputs.csv",
        f"Largest price that saves, robot alone, lockbolt at 1M "
        f"({COST.lockbolt_price(PRICES, Q_LB):.3f} USD): "
        + ", ".join(f"T = {t:g} s {pm[t]:.3f}" for t in T_S)
        + " USD",
        f"cost.py unchanged (711): candidate {base(V_10MW):.3f} USD at 60,000; "
        f"break-even T = 2 s {fmt(volume_needed(base, pm[2.0]))}",
        "",
        "(1) Price of the special at 60,000 a year, USD (tooling + setup share)",
        f"{'route':<12}" + "".join(f"{c:>18}" for c in CASES),
    ]
    for r in ROUTES:
        row = "".join(
            f"{price(r, V_10MW, c):>10.3f} ({tool_setup_share(r, V_10MW, c):>4.0%})" for c in CASES
        )
        lines.append(f"{r:<12}{row}")
    lines += ["", "(2) Break-even volume, fasteners a year (MW a year at 4 x 650 W)"]
    lines.append(f"{'route, T':<20}" + "".join(f"{c:>22}" for c in CASES))
    for r in ROUTES:
        for t in T_S:
            cells = []
            for c in CASES:
                v = break_even(r, c, t)
                cells.append(f"{fmt(v):>14} ({mw(v):>5})")
            lines.append(f"{r + f', {t:g} s':<20}" + "".join(cells))
    lines += [
        "",
        f"(3) Margin at 60,000 a year against {pm[2.0]:.3f} USD "
        "(robot T = 2 s, lockbolt at 1M), USD",
        f"{'route':<12}" + "".join(f"{c:>10}" for c in CASES),
    ]
    for r in ROUTES:
        lines.append(
            f"{r:<12}" + "".join(f"{pm[2.0] - price(r, V_10MW, c):>+10.3f}" for c in CASES)
        )
    runs = INP[("all", "runs_per_year")]["central"]
    lines += [
        "",
        f"MOQ check: 60,000 a year in {runs:g} runs = {V_10MW / runs:,.0f} a run; "
        "published custom-rivet minimum 25,000 an order (S8)",
    ]
    return "\n".join(lines) + "\n"


def main() -> int:
    sys.stdout.write(report())
    return 0


if __name__ == "__main__":
    sys.exit(main())
