"""Module-fastening cost per installed watt, set by a crew, from data.csv.

Run: python3 -I research/installation/baseline.py
Prints low, central and high USD/W for each fastening method, the context
(module installation labour, installed cost) and the ranked costs a better
fastener could remove. Every input and its basis is a row of data.csv; the
"low" column of each row is the value used in the low-cost case (so the
module's watts are highest there).
"""

import csv
import os
import sys

CASES = ("low", "central", "high")
METHODS = ("lockbolt", "bolt", "single_bolt_clamp", "rivet")
HERE = os.path.dirname(os.path.abspath(__file__))
NREL_W_PER_M2 = 206.0  # NREL Q1-2024 module efficiency 0.206 kW/m2

Data = dict[tuple[str, str], dict[str, float]]


def load(path: str) -> Data:
    data: Data = {}
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            data[(row["method"], row["term"])] = {c: float(row[c]) for c in CASES}
    return data


def val(data: Data, method: str, term: str, case: str) -> float:
    return data[(method, term)][case]


def rate(data: Data, case: str) -> float:
    """Loaded crew rate, USD/h."""
    return val(data, "all", "wage", case) * (1 + val(data, "all", "burden", case))


def seconds_each(data: Data, m: str, case: str) -> float:
    terms = ("handle_s", "two_side_s", "set_s", "mark_s", "audit_s", "inspect_s")
    rework = val(data, m, "rework_frac", case) * val(data, m, "rework_s", case)
    return sum(val(data, m, t, case) for t in terms) + rework


def fastening(data: Data, m: str, case: str) -> tuple[float, float, float]:
    """Return (USD of parts a module, person-seconds a module, USD/W)."""
    n = val(data, m, "n", case)
    seconds = n * seconds_each(data, m, case)
    parts = n * val(data, m, "part_usd", case) + val(data, m, "bond_usd", case)
    usd = parts + seconds / 3600 * rate(data, case)
    return parts, seconds, usd / val(data, "all", "module_w", case)


def items(data: Data, m: str, case: str) -> dict[str, float]:
    """Costs a better fastener could remove, USD/W, for one method and case."""
    n = val(data, m, "n", case)
    w = val(data, "all", "module_w", case)

    def lab(seconds: float) -> float:
        return n * seconds / 3600 * rate(data, case) / w

    def g(term: str) -> float:
        return val(data, m, term, case)

    _, seconds, _ = fastening(data, m, case)
    burden = 1 + val(data, "all", "burden", case)
    premium = val(data, "all", "wage_skilled", case) - val(data, "all", "wage", "central")
    return {
        "part cost and part count": n * g("part_usd") / w,
        "staging and alignment (handling)": lab(g("handle_s")),
        "setting the fastener": lab(g("set_s")),
        "two-sided access": lab(g("two_side_s")),
        "torque, marks and audits": lab(g("mark_s") + g("audit_s")),
        "inspection": lab(g("inspect_s")),
        "rework": lab(g("rework_frac") * g("rework_s")),
        "bonding parts": g("bond_usd") / w,
        "crew skill (ironworker vs installer rate)": max(premium, 0) * burden * seconds / 3600 / w,
    }


def context(data: Data, case: str) -> list[tuple[str, float]]:
    w = val(data, "all", "module_w", case)
    install_s = val(data, "context", "module_install_s", case)
    sbos = val(data, "context", "sbos_labour_h_m2", case) * val(data, "context", "sbos_wage", case)
    burden = 1 + val(data, "all", "burden", case)
    return [
        (
            "installed cost, US utility-scale tracking",
            val(data, "context", "installed_usd_w", case),
        ),
        (
            "module installation labour (crew, whole module)",
            install_s / 3600 * rate(data, case) / w,
        ),
        ("NREL structural labour (piles+tracker+modules)", sbos * burden / NREL_W_PER_M2),
    ]


def report(data: Data) -> str:
    lines = ["Module-fastening cost, crew, USD/W (parts + crew time at loaded rate)"]
    lines.append(
        f"{'method':<20}{'low':>10}{'central':>10}{'high':>10}"
        f"{'parts $/mod':>13}{'person-s/mod':>14}"
    )
    result = {m: [fastening(data, m, c) for c in CASES] for m in METHODS}
    for m, vals in result.items():
        cells = "".join(f"{v[2]:>10.5f}" for v in vals)
        lines.append(f"{m:<20}{cells}{vals[1][0]:>13.2f}{vals[1][1]:>14.1f}")
    lines += ["", "Context, USD/W"]
    ctx = [context(data, c) for c in CASES]
    for i, (label, _) in enumerate(ctx[0]):
        lines.append(f"{label:<50}" + "".join(f"{ctx[k][i][1]:>10.4f}" for k in range(3)))
    lock = result["lockbolt"]
    share = lock[1][2] / val(data, "context", "installed_usd_w", "central")
    lines.append(f"lockbolt fastening share of installed cost (central): {share * 100:.2f} %")
    most = " / ".join(f"{v[2]:.5f}" for v in lock)
    lines.append(
        f"Most a fastener could save, USD/W (today's lockbolt joint made free and instant): {most}"
    )
    for m in ("lockbolt", "bolt"):
        lines += [
            "",
            f"Costs a better fastener could remove, {m} baseline, USD/W (central [low-high])",
        ]
        per_case = [items(data, m, c) for c in CASES]
        ranked = sorted(per_case[1], key=lambda k: -per_case[1][k])
        for i, k in enumerate(ranked, 1):
            lo, ce, hi = (p[k] for p in per_case)
            lines.append(f"{i}. {k:<44}{ce:.5f} [{min(lo, hi):.5f}-{max(lo, hi):.5f}]")
    return "\n".join(lines) + "\n"


def main() -> int:
    sys.stdout.write(report(load(os.path.join(HERE, "data.csv"))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
