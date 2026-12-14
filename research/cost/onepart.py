"""Can a one-part special blind fastener pay at 10 MW a year? With 711's bias corrections (715).

Run: python3 -I research/cost/onepart.py
Adds two `one-part` routes to special.py's (714): a special whose locating and bonding features are
formed in the rivet's own head by a modified cold-heading die, so the stamped part, its die, setup
and assembly are gone. `1p-shared` is 714's `shared` route (a maker's similar rivet line: own body
die set, stock mandrel, the maker's assembly line) without the stamped part; `1p-published` is
714's `published` route (Magna-Lok at its published volume fit plus the special's own die and
setup) without it. The modified head's die costs are in onepart_inputs.csv (die set on 714's
spread, an extra insert for the teeth, an extra forming pass in the high case only).

Bias corrections (711, research/verdict/bias.py), applied to cost.py's modelled items before the
markup and never to a published stock price:
  B1  machine + setup x k, k solved so that cost.py's lockbolt at 1,000,000 meets the published fit
      (no k >= 0 does, so k = 0, the floor, as in 711);
  B2  every modelled item except tooling x s, s = published lockbolt / model lockbolt at 1,000,000;
      tooling is left as 714 sourced it so that the sourced tooling and the bias stay separable.
Every route is priced at 60,000 a year, held against the largest price that saves (robot alone,
lockbolt at 1,000,000; T = 2 s and 5 s), and its break-even found in fasteners and MW a year.
"""

import csv
import importlib.util
import os
import sys
from types import ModuleType

HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name: str, *path: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, *path))
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


SP = _load("special", "special.py")
BIAS = _load("bias", "..", "verdict", "bias.py")
COST = SP.COST
CASES = SP.CASES
V_10MW = SP.V_10MW
T_S = SP.T_S
ONE_PART = ("1p-shared", "1p-published")
ROUTES = (*SP.ROUTES, *ONE_PART)
RIVET = "(b) blind rivet, Al body + steel mandrel"
BIASES = ("none", "B1", "B2")

with open(os.path.join(HERE, "onepart_inputs.csv"), newline="") as _f:
    OVERRIDES = list(csv.DictReader(_f))


def _lb_1m() -> float:
    return float(COST.lockbolt_price(SP.PRICES, SP.Q_LB))


def bias_k() -> float:
    k = BIAS.solve_k(_lb_1m())
    return 0.0 if k is None else float(k)


def bias_s() -> float:
    return _lb_1m() / float(BIAS.price(COST.LOCKBOLT, SP.Q_LB, "central"))


K, S = bias_k(), bias_s()


def inputs_for(case: str) -> dict[tuple[str, str], dict[str, float]]:
    """714's shared inputs for `case` with the modified head's figures in the central column."""
    inp: dict[tuple[str, str], dict[str, float]] = SP.inputs_for("shared", case)
    vals = {(r["component"], r["term"]): float(r[case]) for r in OVERRIDES}
    extra = vals.pop(("body", "extra_tooling_usd"))
    for key, v in vals.items():
        inp[key]["central"] = v
    inp[("body", "tooling_usd")]["central"] += extra
    return inp


def items(route: str, volume: float, case: str) -> dict[str, float]:
    """USD a piece by item before markup; 'stock rivet' is a published price (with markup)."""
    if route in SP.ROUTES:
        return dict(SP.items(route, volume, case))
    inp = inputs_for(case)
    if route == "1p-shared":
        return dict(COST.part_items(inp, RIVET, volume, "central"))
    body = COST.component_cost(inp, "body", volume, "central")
    out = dict.fromkeys(COST.ITEMS, 0.0)
    out["tooling"] = body["tooling"] - inp[("body", "wear_usd_k")]["central"] / 1000
    out["setup"] = body["setup"]
    ppm2 = inp[("body", "ppm2")]["central"]
    if ppm2 > 0:  # the extra forming pass only; the heading stroke is in the stock price
        oee = inp[("all", "oee")]["central"]
        out["machine"] = inp[("body", "usd_h2")]["central"] / (ppm2 * 60 * oee)
    out["stock rivet"] = float(COST.rivet_price(SP.PRICES, volume))
    return out


def scale(item: str, bias: str) -> float:
    if bias == "B1":
        return K if item in ("machine", "setup") else 1.0
    if bias == "B2":
        return 1.0 if item == "tooling" else S
    return 1.0


def terms(route: str, volume: float, case: str, bias: str = "none") -> dict[str, float]:
    """USD a piece by item as sold (markup included, bias applied)."""
    it = items(route, volume, case)
    stock = it.pop("stock rivet", None)
    m = 1 + SP.markup()
    out = {k: v * scale(k, bias) * m for k, v in it.items()}
    if stock is not None:
        out["stock rivet"] = stock
    return out


def price(route: str, volume: float, case: str, bias: str = "none") -> float:
    return sum(terms(route, volume, case, bias).values())


def break_even(route: str, case: str, t: float, bias: str = "none") -> float | None:
    v = SP.volume_needed(lambda v: price(route, v, case, bias), SP.p_max(t))
    return None if v is None else float(v)


def best_route() -> str:
    return str(min(ROUTES, key=lambda r: price(r, V_10MW, "central")))


def r3_rows() -> list[tuple[str, str, str, float, float, float | None, float | None]]:
    """(route, bias, case, price at 60k, margin vs T = 2 s, break-even T = 2 s, T = 5 s)."""
    pm = SP.p_max(2.0)
    rows = []
    for r in ROUTES:
        for b in BIASES:
            for c in CASES:
                p = price(r, V_10MW, c, b)
                rows.append(
                    (r, b, c, p, pm - p, break_even(r, c, 2.0, b), break_even(r, c, 5.0, b))
                )
    return rows


def _be(v: float | None) -> str:
    if v is not None and v <= 1e4:  # the search's floor: break-even at or below 10,000
        return "<=10,000 (<=2)"
    return f"{SP.fmt(v)} ({SP.mw(v)})"


def report() -> str:
    pm = {t: SP.p_max(t) for t in T_S}
    lines = [
        f"One-part routes {', '.join(ONE_PART)}; modified head in onepart_inputs.csv; "
        f"limit at 60,000: T = 2 s {pm[2.0]:.3f}, T = 5 s {pm[5.0]:.3f} USD "
        f"(robot alone, lockbolt at 1M {_lb_1m():.3f})",
        f"Bias (711): B1 machine + setup x k, k = {K:.3f} (floor: no k >= 0 meets the published "
        f"lockbolt); B2 every item but tooling x s, s = {S:.3f}",
        "",
        "(1) Price at 60,000 a year, USD (margin against T = 2 s limit)",
        f"{'route':<14}{'bias':<6}" + "".join(f"{c:>18}" for c in CASES),
    ]
    rows = r3_rows()
    for i in range(0, len(rows), 3):
        r, b = rows[i][0], rows[i][1]
        cells = "".join(f"{x[3]:>9.3f} ({x[4]:+.3f})" for x in rows[i : i + 3])
        lines.append(f"{r:<14}{b:<6}{cells}")
    for t, col in ((2.0, 5), (5.0, 6)):
        lines += [
            "",
            f"({2 if t == 2.0 else 3}) Break-even, T = {t:g} s, fasteners a year (MW a year)",
            f"{'route':<14}{'bias':<6}" + "".join(f"{c:>22}" for c in CASES),
        ]
        for i in range(0, len(rows), 3):
            r, b = rows[i][0], rows[i][1]
            cells = "".join(f"{_be(x[col]):>22}" for x in rows[i : i + 3])  # type: ignore[arg-type]
            lines.append(f"{r:<14}{b:<6}{cells}")
    best = best_route()
    lines += ["", f"(4) R4: terms of the best route ({best}, no bias) at 60,000, USD as sold"]
    lines.append(f"{'term':<20}" + "".join(f"{c:>10}" for c in CASES))
    tt = {c: terms(best, V_10MW, c) for c in CASES}
    for k in tt["central"]:
        if any(tt[c][k] for c in CASES):
            lines.append(f"{k:<20}" + "".join(f"{tt[c][k]:>10.3f}" for c in CASES))
    lines.append(f"{'price':<20}" + "".join(f"{price(best, V_10MW, c):>10.3f}" for c in CASES))
    for c in CASES:
        top = max(tt[c], key=lambda k: tt[c][k])
        gap = price(best, V_10MW, c) - pm[2.0]
        what = "must fall by" if gap > 0 else "may rise by"
        lines.append(
            f"{c}: largest term {top} {tt[c][top]:.3f}; to reach {pm[2.0]:.3f} it {what} "
            f"{abs(gap):.3f} ({abs(gap) / tt[c][top]:.0%} of it)"
        )
    tool = {c: tt[c]["tooling"] for c in CASES}
    lines.append(
        "die set + insert that meets the limit at 60,000 (central, over 3 years): "
        f"{die_at_limit():,.0f} USD (central {inputs_total_die('central'):,.0f}; "
        f"tooling term {tool['central']:.3f} USD)"
    )
    return "\n".join(lines) + "\n"


def inputs_total_die(case: str) -> float:
    return float(inputs_for(case)[("body", "tooling_usd")]["central"])


def die_at_limit() -> float:
    """Head die set + insert, USD, at which the best route meets the T = 2 s limit (central)."""
    best = best_route()
    it = terms(best, V_10MW, "central")
    rest = sum(it.values()) - it["tooling"]
    a = SP.INP[("all", "amort_years")]["central"]
    wear = it["tooling"] - inputs_total_die("central") / (a * V_10MW) * (1 + SP.markup())
    return float((SP.p_max(2.0) - rest - wear) / (1 + SP.markup()) * a * V_10MW)


def main() -> int:
    sys.stdout.write(report())
    return 0


if __name__ == "__main__":
    sys.exit(main())
