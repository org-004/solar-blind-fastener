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


def load(path):
    data = {}
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            vals = {c: float(row[c]) for c in CASES}
            data[(row["method"], row["term"])] = vals
    return data


def fastening(data, method, case):
    """Return (USD per module parts, person-seconds per module, USD/W)."""
    g = lambda term: data[(method, term)][case]
    a = lambda term: data[("all", term)][case]
    n = g("n")
    seconds_each = (g("handle_s") + g("two_side_s") + g("set_s") + g("mark_s")
                    + g("audit_s") + g("inspect_s")
                    + g("rework_frac") * g("rework_s"))
    seconds = n * seconds_each
    parts = n * g("part_usd") + g("bond_usd")
    rate = a("wage") * (1 + a("burden"))
    usd = parts + seconds / 3600 * rate
    return parts, seconds, usd / a("module_w")


def items(data, method, case):
    """Costs a better fastener could remove, USD/W, for one method and case."""
    g = lambda term: data[(method, term)][case]
    a = lambda term: data[("all", term)][case]
    n, w = g("n"), a("module_w")
    rate = a("wage") * (1 + a("burden"))
    lab = lambda s: n * s / 3600 * rate / w
    _, seconds, _ = fastening(data, method, case)
    skill = (a("wage_skilled") - data[("all", "wage")]["central"]) * (1 + a("burden"))
    return {
        "part cost and part count": n * g("part_usd") / w,
        "staging and alignment (handling)": lab(g("handle_s")),
        "setting the fastener": lab(g("set_s")),
        "two-sided access": lab(g("two_side_s")),
        "torque, marks and audits": lab(g("mark_s") + g("audit_s")),
        "inspection": lab(g("inspect_s")),
        "rework": lab(g("rework_frac") * g("rework_s")),
        "bonding parts": g("bond_usd") / w,
        "crew skill (ironworker vs installer rate)": max(skill, 0) * seconds / 3600 / w,
    }


def main():
    data = load(os.path.join(HERE, "data.csv"))
    out = sys.stdout.write
    out("Module-fastening cost, crew, USD/W (parts + crew time at loaded rate)\n")
    out(f"{'method':<20}{'low':>10}{'central':>10}{'high':>10}"
        f"{'parts $/mod':>13}{'person-s/mod':>14}\n")
    result = {}
    for m in METHODS:
        vals = [fastening(data, m, c) for c in CASES]
        result[m] = vals
        out(f"{m:<20}" + "".join(f"{v[2]:>10.5f}" for v in vals)
            + f"{vals[1][0]:>13.2f}{vals[1][1]:>14.1f}\n")

    out("\nContext, USD/W\n")
    ctx = lambda t, c: data[("context", t)][c]
    a = lambda t, c: data[("all", t)][c]
    for label, f in (
        ("installed cost, US utility-scale tracking",
         lambda c: ctx("installed_usd_w", c)),
        ("module installation labour (crew, whole module)",
         lambda c: ctx("module_install_s", c) / 3600 * a("wage", c)
         * (1 + a("burden", c)) / a("module_w", c)),
        ("NREL structural labour (piles+tracker+modules)",
         lambda c: ctx("sbos_labour_h_m2", c) * ctx("sbos_wage", c)
         * (1 + a("burden", c)) / 206.0),  # NREL Q1-2024: 0.206 kW/m2
    ):
        out(f"{label:<50}" + "".join(f"{f(c):>10.4f}" for c in CASES) + "\n")
    share = result["lockbolt"][1][2] / ctx("installed_usd_w", "central")
    out(f"lockbolt fastening share of installed cost (central): {share * 100:.2f} %\n")
    out("Most a fastener could save, USD/W (today's lockbolt joint made free and instant): "
        + " / ".join(f"{v[2]:.5f}" for v in result["lockbolt"]) + "\n")

    for m in ("lockbolt", "bolt"):
        out(f"\nCosts a better fastener could remove, {m} baseline, USD/W (central [low-high])\n")
        per_case = [items(data, m, c) for c in CASES]
        ranked = sorted(per_case[1], key=lambda k: -per_case[1][k])
        for i, k in enumerate(ranked, 1):
            lo, ce, hi = (p[k] for p in per_case)
            out(f"{i}. {k:<44}{ce:.5f} [{min(lo, hi):.5f}-{max(lo, hi):.5f}]\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
