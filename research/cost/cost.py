"""What a custom blind fastener costs to make, and the part price and set time it must beat.

Run: python3 -I research/cost/cost.py
Prints (1) the published price-vs-quantity fit of 1/4-in lockbolts and structural blind rivets
(prices.csv), at 60,000 and 1,000,000 pieces; (2) the cost to make each reference part at
60,000, 600,000 and 6,000,000 a year by its process (inputs.csv), low / central / high, and
the price a contract maker would ask; (3) the saving in USD/W of a new fastener at part price P
and set time T against today's lockbolt joint, by crew (research/installation, 698) and by a
robot alone (research/robotics, 705); and the largest P that still saves at T = 2, 5, 10 s.
"low" is the low-cost case in every column.
"""

import csv
import importlib.util
import math
import os
import sys
from types import ModuleType

CASES = ("low", "central", "high")
VOLUMES = (60_000, 600_000, 6_000_000)
T_S = (2.0, 5.0, 10.0)
P_GRID = (0.02, 0.05, 0.10, 0.20, 0.30, 0.50)
Q_FIT = (60_000, 1_000_000)
HERE = os.path.dirname(os.path.abspath(__file__))
COMPONENT_TERMS = (
    "mass_g",
    "usd_kg",
    "scrap",
    "ppm1",
    "usd_h1",
    "ppm2",
    "usd_h2",
    "tooling_usd",
    "wear_usd_k",
    "setup_h",
    "heat_usd_kg",
    "heat_lot_usd",
    "coat_usd_kg",
    "coat_lot_usd",
)
ITEMS = ("material", "machine", "tooling", "setup", "heat treat", "coating")
PARTS: dict[str, tuple[str, ...]] = {
    "(a) lockbolt pin + collar, cold headed": ("pin", "collar"),
    "(b) blind rivet, Al body + steel mandrel": ("body", "mandrel", "assembly"),
    "(c1) stamped steel locating feature": ("stamped",),
    "(c2) turned aluminium locating feature": ("turned",),
    "(b) + (c1) candidate blind fastener": ("body", "mandrel", "assembly", "stamped"),
}
CANDIDATE = "(b) + (c1) candidate blind fastener"
LOCKBOLT = "(a) lockbolt pin + collar, cold headed"
V_MAX = 1e8  # volumes searched up to 100 million a year


def _load_module(name: str, *path: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, "..", *path))
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


VALUE = _load_module("value", "robotics", "value.py")
BASE = VALUE.BASE

Inputs = dict[tuple[str, str], dict[str, float]]


def load_inputs(path: str) -> Inputs:
    with open(path, newline="") as f:
        return {
            (r["component"], r["term"]): {c: float(r[c]) for c in CASES} for r in csv.DictReader(f)
        }


def load_prices(path: str) -> list[dict[str, str]]:
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


# --- (1) published prices: price = a * Q^-b, one slope a family, fitted within part groups ---


def each(row: dict[str, str]) -> float:
    return float(row["usd_pack"]) / float(row["pack_qty"])


def slope(prices: list[dict[str, str]], family: str) -> float:
    """Exponent b of price ~ Q^-b: least squares on log-log, within each part group
    (fixed effects), so that dearer and cheaper parts do not bias the slope."""
    groups: dict[str, list[tuple[float, float]]] = {}
    for r in prices:
        if r["family"] == family:
            groups.setdefault(r["group"], []).append(
                (math.log(float(r["pack_qty"])), math.log(each(r)))
            )
    sxy = sxx = 0.0
    for pts in groups.values():
        if len(pts) < 2:
            continue
        mx = sum(p[0] for p in pts) / len(pts)
        my = sum(p[1] for p in pts) / len(pts)
        sxy += sum((x - mx) * (y - my) for x, y in pts)
        sxx += sum((x - mx) ** 2 for x, _ in pts)
    return -sxy / sxx


def fitted_price(prices: list[dict[str, str]], role: str, q: float) -> float:
    """Price each at order quantity q for the reference part with this role."""
    ref = next(r for r in prices if r["role"] == role)
    b = slope(prices, ref["family"])
    return float(each(ref) * (q / float(ref["pack_qty"])) ** -b)


def lockbolt_price(prices: list[dict[str, str]], q: float) -> float:
    return fitted_price(prices, "ref_pin", q) + fitted_price(prices, "ref_collar", q)


def rivet_price(prices: list[dict[str, str]], q: float) -> float:
    return fitted_price(prices, "ref_rivet", q)


# --- (2) cost to make ---


def component_cost(inp: Inputs, comp: str, volume: float, case: str) -> dict[str, float]:
    """USD a piece by item for one component made at `volume` a year."""

    def g(term: str) -> float:
        return inp[(comp, term)][case]

    def a(term: str) -> float:
        return inp[("all", term)][case]

    kg = g("mass_g") / 1000
    runs = a("runs_per_year")
    oee = a("oee")
    machine = 0.0
    for ppm, rate in (("ppm1", "usd_h1"), ("ppm2", "usd_h2")):
        if g(ppm) > 0:
            machine += g(rate) / (g(ppm) * 60 * oee)
    heat = coat = 0.0
    if g("heat_usd_kg") > 0:
        heat = max(g("heat_usd_kg") * kg * volume, g("heat_lot_usd") * runs) / volume
    if g("coat_usd_kg") > 0:
        coat = max(g("coat_usd_kg") * kg * volume, g("coat_lot_usd") * runs) / volume
    return {
        "material": kg * (1 + g("scrap")) * g("usd_kg"),
        "machine": machine,
        "tooling": g("tooling_usd") / (a("amort_years") * volume) + g("wear_usd_k") / 1000,
        "setup": runs * g("setup_h") * g("usd_h1") / volume,
        "heat treat": heat,
        "coating": coat,
    }


def part_items(inp: Inputs, part: str, volume: float, case: str) -> dict[str, float]:
    out = dict.fromkeys(ITEMS, 0.0)
    for comp in PARTS[part]:
        for k, v in component_cost(inp, comp, volume, case).items():
            out[k] += v
    return out


def part_cost(inp: Inputs, part: str, volume: float, case: str) -> float:
    return sum(part_items(inp, part, volume, case).values())


def part_price(inp: Inputs, part: str, volume: float, case: str) -> float:
    """Price from a contract maker: cost to make plus its markup."""
    return part_cost(inp, part, volume, case) * (1 + inp[("all", "markup")][case])


def volume_needed(inp: Inputs, p_max: float) -> float | None:
    """Smallest volume a year (1e4..V_MAX) at which the candidate's central price <= p_max."""
    lo, hi = 1e4, V_MAX
    if part_price(inp, CANDIDATE, hi, "central") > p_max:
        return None
    if part_price(inp, CANDIDATE, lo, "central") <= p_max:
        return lo
    for _ in range(60):
        mid = math.sqrt(lo * hi)
        if part_price(inp, CANDIDATE, mid, "central") > p_max:
            lo = mid
        else:
            hi = mid
    return hi


# --- (3) break-even against the lockbolt joint ---


class BreakEven:
    """Saving of a new fastener (price P, set time T) against today's lockbolt joint.

    Crew: the new fastener's set time T replaces the lockbolt's set and two-sided hold
    (698 set_s + two_side_s); handling, inspection and rework stay as the lockbolt's.
    Robot: 705's robot alone with one tool at T against 705's robot placing with people
    fastening lockbolts behind it. Parts: 4 a module at P against the lockbolt's price."""

    def __init__(self) -> None:
        self.m = VALUE.model()
        self.crew = self.m.crew

    def n(self, case: str) -> float:
        return float(BASE.val(self.crew, "lockbolt", "n", case))

    def watts(self, case: str) -> float:
        return float(self.m.watts(case))

    def lockbolt_usd(self, case: str) -> float:
        return float(BASE.val(self.crew, "lockbolt", "part_usd", case))

    def time_value(self, mode: str, t: float, case: str) -> float:
        """USD a fastener that set time T saves (negative: costs) against the lockbolt."""
        if mode == "crew":
            saved_s = sum(BASE.val(self.crew, "lockbolt", k, case) for k in ("set_s", "two_side_s"))
            return float((saved_s - t) * BASE.rate(self.crew, case) / 3600)
        b = self.m.robot_with_people(case)[0]
        c = self.m.robot_alone(case, t)[0]
        return float((b - c) * self.watts(case) / self.n(case))

    def p_max(self, mode: str, t: float, case: str, lockbolt_usd: float | None = None) -> float:
        p_lb = self.lockbolt_usd(case) if lockbolt_usd is None else lockbolt_usd
        return p_lb + self.time_value(mode, t, case)

    def saving(self, mode: str, p: float, t: float, case: str) -> float:
        """USD/W saved by a new fastener at price p and set time t."""
        return self.n(case) * (self.p_max(mode, t, case) - p) / self.watts(case)


# --- report ---


def _row(label: str, vals: list[float], fmt: str = ">10.3f", width: int = 46) -> str:
    return f"{label:<{width}}" + "".join(f"{v:{fmt}}" for v in vals)


def report(inp: Inputs, prices: list[dict[str, str]]) -> str:
    be = BreakEven()
    lines = ["(1) Published price each, USD, fitted price = a * Q^-b (Q = order quantity)"]
    for fam in ("lockbolt", "blind"):
        n = sum(1 for r in prices if r["family"] == fam)
        lines.append(f"{fam:<10} slope b = {slope(prices, fam):.3f} from {n} list prices")
    lines.append(f"{'':<46}" + "".join(f"{'Q=' + format(q, ','):>12}" for q in Q_FIT))
    lines.append(
        _row(
            "lockbolt pin + collar (MGPT-R8-10G + MGC-F8)",
            [lockbolt_price(prices, q) for q in Q_FIT],
            ">12.3f",
        )
    )
    lines.append(
        _row(
            "structural blind rivet (Magna-Lok MGLP-B8-6)",
            [rivet_price(prices, q) for q in Q_FIT],
            ">12.3f",
        )
    )

    lines += [
        "",
        "(2) Cost to make, USD a piece (low / central / high), and contract maker's price",
    ]
    lines.append(
        f"{'part':<40}{'a year':>10}" + "".join(f"{c:>9}" for c in CASES) + f"{'price c':>9}"
    )
    for part in PARTS:
        for v in VOLUMES:
            costs = [part_cost(inp, part, v, c) for c in CASES]
            lines.append(
                f"{part[:39]:<40}{v:>10,}"
                + "".join(f"{x:>9.3f}" for x in costs)
                + f"{part_price(inp, part, v, 'central'):>9.3f}"
            )
    lines += ["", f"Central cost by item, {CANDIDATE}, USD a piece"]
    lines.append(f"{'item':<40}" + "".join(f"{v:>10,}" for v in VOLUMES))
    per_v = [part_items(inp, CANDIDATE, v, "central") for v in VOLUMES]
    for k in ITEMS:
        lines.append(f"{k:<40}" + "".join(f"{p[k]:>10.3f}" for p in per_v))

    lines += ["", "(3) Saving against the lockbolt joint, USD/W, central (698 lockbolt 0.29 USD)"]
    lines.append(f"{'part price P, USD':<26}" + "".join(f"{p:>8.2f}" for p in P_GRID))
    for mode in ("crew", "robot"):
        for t in T_S:
            lines.append(
                f"{mode + f', T = {t:g} s':<26}"
                + "".join(f"{be.saving(mode, p, t, 'central'):>8.4f}" for p in P_GRID)
            )

    lines += [
        "",
        "Largest part price P that still saves, USD a fastener (698 lockbolt price per case)",
    ]
    head = "".join(f"{m[:5] + ' ' + c[:4]:>10}" for m in ("crew", "robot") for c in CASES)
    lines.append(f"{'set time':<16}{head}")
    for t in T_S:
        vals = [be.p_max(m, t, c) for m in ("crew", "robot") for c in CASES]
        lines.append(_row(f"T = {t:g} s", vals, width=16))

    lp60, lp1m = (lockbolt_price(prices, q) for q in Q_FIT)
    bases = [("698 list 0.29", None), ("fit 60k", lp60), ("fit 1M", lp1m)]
    lines += ["", "Largest P, central, against the lockbolt bought at volume"]
    head = "".join(f"{m[:5] + ' ' + b[0][:7]:>14}" for m in ("crew", "robot") for b in bases)
    lines.append(f"{'set time':<16}{head}")
    for t in T_S:
        vals = [be.p_max(m, t, "central", b[1]) for m in ("crew", "robot") for b in bases]
        lines.append(_row(f"T = {t:g} s", vals, ">14.3f", width=16))

    lines += ["", "Check: model (a) at 6,000,000 a year against published volume prices, USD"]
    lines.append(
        _row(
            "model (a) price, low / central / high",
            [part_price(inp, LOCKBOLT, 6e6, c) for c in CASES],
        )
    )
    lines.append(
        f"published: fit at 1M {lp1m:.3f}; NREL 3.3 USD/kg x 8 g {be.lockbolt_usd('low'):.3f}"
    )

    lines += ["", f"Verdict at 60,000 a year: {CANDIDATE}"]
    prices_60k = {c: part_price(inp, CANDIDATE, VOLUMES[0], c) for c in ("low", "central")}
    lines.append(
        f"price from a contract maker, central {prices_60k['central']:.3f} USD "
        f"(low-cost case {prices_60k['low']:.3f})"
    )
    lines.append(f"{'margin = largest P - price, USD':<34}" + "".join(f"{b[0]:>14}" for b in bases))
    for c in ("central", "low"):
        for mode in ("crew", "robot"):
            for t in T_S:
                vals = [be.p_max(mode, t, "central", b[1]) - prices_60k[c] for b in bases]
                lines.append(_row(f"{c} price, {mode}, T = {t:g} s", vals, ">+14.3f", width=34))
    lines += ["", "Volume a year at which the central price meets the largest P (central)"]
    lines.append(f"{'':<34}" + "".join(f"{b[0]:>14}" for b in bases))
    for mode in ("crew", "robot"):
        for t in T_S:
            cells = []
            for b in bases:
                need = volume_needed(inp, be.p_max(mode, t, "central", b[1]))
                cells.append(f"{need:>14,.0f}" if need is not None else f"{'never':>14}")
            lines.append(f"{mode + f', T = {t:g} s':<34}" + "".join(cells))
    return "\n".join(lines) + "\n"


def main() -> int:
    inp = load_inputs(os.path.join(HERE, "inputs.csv"))
    prices = load_prices(os.path.join(HERE, "prices.csv"))
    sys.stdout.write(report(inp, prices))
    return 0


if __name__ == "__main__":
    sys.exit(main())
