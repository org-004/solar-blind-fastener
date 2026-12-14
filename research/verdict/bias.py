"""Break-even volume of a custom blind fastener: low/central range, and cost.py's bias.

Run: python3 -I research/verdict/bias.py
Reads research/cost/cost.py (707) and changes none of its inputs. Prints (1) the volume a year at
which the candidate's contract price meets the largest price that still saves (robot alone, T = 2
s, against a lockbolt bought at 1,000,000 a year), for the low-cost and central cases, in
fasteners and MW a year at four fasteners a 650 W module; (2) ours, R4 of task 711: the same
volume after the model's machine and setup terms are scaled by k so that the lockbolt (a) it
prices at 1,000,000 a year matches the published fit, 0.042 USD; if no k >= 0 reaches it, k = 0 is
the floor and a uniform scale of every cost item is printed too.
"""

import importlib.util
import os
import sys
from collections.abc import Callable
from functools import partial
from types import ModuleType

HERE = os.path.dirname(os.path.abspath(__file__))
W_MODULE = 650.0  # W a module (R1 of task 711)
PER_MODULE = 4  # fasteners a module
Q_LB = 1_000_000  # lockbolt bought at volume
T_ROBOT = 2.0  # s a fastener, robot alone


def _load(name: str, *path: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, "..", *path))
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


COST = _load("cost", "cost", "cost.py")
INP = COST.load_inputs(os.path.join(HERE, "..", "cost", "inputs.csv"))
PRICES = COST.load_prices(os.path.join(HERE, "..", "cost", "prices.csv"))


def price(part: str, volume: float, case: str, k: float = 1.0, s: float = 1.0) -> float:
    """Contract price of `part`, machine and setup scaled by k, then every item by s."""
    items = COST.part_items(INP, part, volume, case)
    cost = sum(v * (k if name in ("machine", "setup") else 1.0) for name, v in items.items())
    return float(cost * s * (1 + INP[("all", "markup")][case]))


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


def mw(v: float | None) -> str:
    return "never" if v is None else f"{v / PER_MODULE * W_MODULE / 1e6:,.0f} MW"


def fmt(v: float | None) -> str:
    return "never" if v is None else f"{v:,.0f}"


def solve_k(target: float) -> float | None:
    """k on machine + setup so that lockbolt (a) central at Q_LB prices at target; None if k < 0."""
    if price(COST.LOCKBOLT, Q_LB, "central", k=0.0) > target:
        return None
    lo, hi = 0.0, 1.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if price(COST.LOCKBOLT, Q_LB, "central", k=mid) < target else (lo, mid)
    return hi


def report() -> str:
    lb_1m = float(COST.lockbolt_price(PRICES, Q_LB))
    p_max = float(COST.BreakEven().p_max("robot", T_ROBOT, "central", lb_1m))
    out = [
        f"Largest P that saves, robot alone T = {T_ROBOT:g} s, lockbolt at 1M ({lb_1m:.3f} USD): "
        f"{p_max:.3f} USD",
        "",
        "(1) Break-even volume of the candidate, fasteners a year (MW a year at 4 x 650 W)",
    ]
    for case in ("low", "central"):
        v = volume_needed(partial(price, COST.CANDIDATE, case=case), p_max)
        out.append(f"{case + ' case':<44}{fmt(v):>14}  ({mw(v)})")
    lb_model = price(COST.LOCKBOLT, Q_LB, "central")
    lb_floor = price(COST.LOCKBOLT, Q_LB, "central", k=0.0)
    out += [
        "",
        "(2) Ours (R4): cost.py's bias. Lockbolt (a), central, made at 1,000,000 a year",
        f"{'model price':<44}{lb_model:>14.3f}",
        f"{'model price with machine + setup at zero (k = 0)':<44}{lb_floor:>14.3f}",
        f"{'published fit at 1M':<44}{lb_1m:>14.3f}",
    ]
    k = solve_k(lb_1m)
    if k is None:
        out.append("no k >= 0 on machine + setup reaches the published price; k = 0 is the floor")
        k = 0.0
    else:
        out.append(f"k on machine + setup that matches it: {k:.3f}")
    s = lb_1m / lb_model
    p60 = partial(price, COST.CANDIDATE, 60_000, "central")
    v_k = volume_needed(lambda x: price(COST.CANDIDATE, x, "central", k=k), p_max)
    v_s = volume_needed(lambda x: price(COST.CANDIDATE, x, "central", s=s), p_max)
    out += [
        f"{'candidate at 60,000, machine + setup x k':<44}{p60(k=k):>14.3f}",
        f"{'break-even, machine + setup x k':<44}{fmt(v_k):>14}  ({mw(v_k)})",
        f"uniform scale of every item s = {s:.3f}",
        f"{'candidate at 60,000, every item x s':<44}{p60(s=s):>14.3f}",
        f"{'break-even, every item x s':<44}{fmt(v_s):>14}  ({mw(v_s)})",
    ]
    return "\n".join(out) + "\n"


def main() -> int:
    sys.stdout.write(report())
    return 0


if __name__ == "__main__":
    sys.exit(main())
