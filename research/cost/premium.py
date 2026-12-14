"""Does the one-part special pay at 10 MW a year with a maker's premium and a sourced die? (716)

Run: python3 -I research/cost/premium.py
715 (onepart.py) passed `1p-published` at 60,000 a year (0.186 USD against 0.215) on two inputs of
ours: the maker sells the modified-head rivet at its stock price (no premium) and the head's die
set + insert costs 6,000 USD. premium_sources.csv holds what makers publish (R1: no premium, tooling
charge or minimum for a modified head; one customising maker's minimum of 50,000) and what dies
cost (R2: catalogue punch-and-die sets 120-400 USD). This reruns 715's one-part routes, no bias:
  1p-published  stock rivet (Magna-Lok fit) x premium + the head's die and setup (715);
  1p-shared     the maker's own similar line (715) with every per-piece item x premium;
  1p-offshore   1p-published on an offshore interlock rivet's listed price (S10) (not Magna-Lok).
Premiums 1x, 1.5x, 2x and S13's sourced 10x; dies at 715's central (6,000, ours), the sourced
punch-and-die set + teeth insert (D1 + S15, 514) and its low (D2 + S15, 148), and S1's tool set.
Each: price at 60,000, margin against the T = 2 s limit (0.215), break-even in fasteners and MW a
year; then the largest premium and die at which 60,000 still passes.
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


OP = _load("onepart", "onepart.py")
SP = OP.SP
V = SP.V_10MW
ROUTES = ("1p-published", "1p-shared", "1p-offshore")
PREMIUMS = ((1.0, "none (715)"), (1.5, "ours"), (2.0, "ours"), (10.0, "S13"))
FIXED = ("tooling", "setup")  # priced on their own; never multiplied by the premium

with open(os.path.join(HERE, "premium_sources.csv"), newline="") as _f:
    SOURCES = list(csv.DictReader(_f))
_SRC = {s["id"]: s for s in [*SOURCES, *SP.SOURCES]}

# head die set + insert, USD: (value, basis)
DIE_LOW = float(_SRC["D2"]["low"]) + float(_SRC["S15"]["low"])
DIE_SOURCED = float(_SRC["D1"]["high"]) + float(_SRC["S15"]["high"])
DIES = (
    (DIE_LOW, "D2 + S15 low"),
    (DIE_SOURCED, "D1 + S15 high"),
    (float(_SRC["S1"]["low"]), "S1 low (whole tool set)"),
    (6000.0, "715 central (ours)"),
    (float(_SRC["S1"]["high"]), "S1 high"),
)
# S10: offshore interlock rivet, USD each by quantity band; the 100,000+ step (0.023) is a
# placeholder (714) and is not used: 0.087 holds above 50,000.
S10_BANDS = ((50_000, 0.087), (20_000, 0.102), (0, 0.132))


def s10_price(volume: float) -> float:
    return next(p for q, p in S10_BANDS if volume >= q)


def _die_term(volume: float, case: str, die: float | None) -> float:
    if die is None:
        return 0.0
    a = SP.INP[("all", "amort_years")]["central"]
    return float((die - OP.inputs_total_die(case)) / (a * volume) * (1 + SP.markup()))


def terms(
    route: str, volume: float, case: str = "central", prem: float = 1.0, die: float | None = None
) -> dict[str, float]:
    """USD a piece by item as sold, with the premium and (if given) the head's die set + insert."""
    base = "1p-published" if route == "1p-offshore" else route
    t = dict(OP.terms(base, volume, case))
    if route == "1p-offshore":
        t["stock rivet"] = s10_price(volume)
    for k in t:
        if k not in FIXED:
            t[k] *= prem
    t["tooling"] += _die_term(volume, case, die)
    return t


def price(
    route: str, volume: float, case: str = "central", prem: float = 1.0, die: float | None = None
) -> float:
    return sum(terms(route, volume, case, prem, die).values())


def break_even(route: str, prem: float = 1.0, die: float | None = None) -> float | None:
    v = SP.volume_needed(lambda v: price(route, v, "central", prem, die), SP.p_max(2.0))
    return None if v is None else float(v)


def premium_at_limit(route: str, die: float | None = None) -> float:
    """Largest premium at which `route` (central) meets the T = 2 s limit at 60,000."""
    t = terms(route, V, "central", 1.0, die)
    fixed = sum(t[k] for k in FIXED)
    return float((SP.p_max(2.0) - fixed) / (sum(t.values()) - fixed))


def die_at_limit(route: str, prem: float = 1.0) -> float:
    """Head die set + insert, USD, at which `route` (central) meets the limit at 60,000."""
    gap = SP.p_max(2.0) - price(route, V, "central", prem)
    a = SP.INP[("all", "amort_years")]["central"]
    return float(OP.inputs_total_die("central") + gap * a * V / (1 + SP.markup()))


def rows() -> list[tuple[str, float, float | None, float, float, float | None]]:
    """(route, premium, die or None for 715's, price at 60k, margin, break-even T = 2 s)."""
    pm = SP.p_max(2.0)
    out = []
    for r in ROUTES:
        for p, _ in PREMIUMS:
            for d in (None, DIE_SOURCED):
                c = price(r, V, "central", p, d)
                out.append((r, p, d, c, pm - c, break_even(r, p, d)))
    for p in (1.0, 1.5):
        for d, _ in DIES:
            c = price("1p-published", V, "central", p, d)
            out.append(("1p-published", p, d, c, pm - c, break_even("1p-published", p, d)))
    return out


def _be(v: float | None) -> str:
    if v is not None and v <= 1e4:
        return "<=10,000 (<=2)"
    return f"{SP.fmt(v)} ({SP.mw(v)})"


def report() -> str:
    pm = SP.p_max(2.0)
    n = {k: sum(1 for s in SOURCES if s["kind"] == k) for k in ("P", "Q")}
    lines = [
        f"R1-R2: {len(SOURCES)} sources in premium_sources.csv (P {n['P']}, Q {n['Q']}); "
        "no maker publishes a premium, tooling charge or minimum for a modified head",
        f"Limit at 60,000 (T = 2 s, robot alone, lockbolt at 1M): {pm:.3f} USD; no bias; central; "
        f"head die: 715 {OP.inputs_total_die('central'):,.0f} (ours), sourced {DIE_SOURCED:,.0f}",
        "",
        "(1) Price at 60,000 a year, USD (margin), and break-even T = 2 s, fasteners a year (MW)",
        f"{'route':<14}{'premium':<9}{'die 715 central':>18}{'break-even':>20}"
        f"{'die sourced':>18}{'break-even':>20}",
    ]
    rs = rows()
    main = rs[: len(ROUTES) * len(PREMIUMS) * 2]
    for i in range(0, len(main), 2):
        a, b = main[i], main[i + 1]
        lines.append(
            f"{a[0]:<14}{f'{a[1]:g}x':<9}{a[3]:>9.3f} ({a[4]:+.3f}){_be(a[5]):>20}"
            f"{b[3]:>9.3f} ({b[4]:+.3f}){_be(b[5]):>20}"
        )
    lines += [
        "premiums: " + ", ".join(f"{p:g}x {why}" for p, why in PREMIUMS),
        "",
        "(2) 1p-published by head die set + insert, central",
        f"{'die USD':>8}  {'basis':<24}{'1x':>18}{'break-even':>18}{'1.5x':>18}{'break-even':>18}",
    ]
    sweep = rs[len(main) :]
    k = len(DIES)
    for j, (d, why) in enumerate(DIES):
        a, b = sweep[j], sweep[k + j]
        lines.append(
            f"{d:>8,.0f}  {why:<24}{a[3]:>9.3f} ({a[4]:+.3f}){_be(a[5]):>18}"
            f"{b[3]:>9.3f} ({b[4]:+.3f}){_be(b[5]):>18}"
        )
    lines += ["", "(3) Where 60,000 a year stops passing (central)"]
    for r in ROUTES:
        lines.append(
            f"{r:<14}largest premium: {premium_at_limit(r):.2f}x at 715's die, "
            f"{premium_at_limit(r, DIE_SOURCED):.2f}x at the sourced die"
        )
    dies = []
    for p in (1.0, 1.5, 2.0):
        d = die_at_limit("1p-published", p)
        dies.append(f"{d:,.0f} USD at {p:g}x" if d > 0 else f"none at {p:g}x (fails at a free die)")
    lines.append("1p-published  largest die set + insert: " + ", ".join(dies))
    return "\n".join(lines) + "\n"


def main() -> int:
    sys.stdout.write(report())
    return 0


if __name__ == "__main__":
    sys.exit(main())
