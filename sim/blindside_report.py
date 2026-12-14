"""Tables for sim/README.md ("Blind-side shapes") from sim/results/blindside_<group>.json.

Per case: the peak force (as sim/flange.py: fracture onset at the slot's edge, else the force
maximum; ">=" when the run ended with the force still rising), the force at which the slot's
edge reaches the fracture criterion, the permanent set after the travel cycles, the force at
which the set reaches the R2 limit, the joint limit (the lower of the peak and that force) and
its margin against 1,621 N and 1,216 N. The R2 set limit is the set today's joint takes at 1,621 N
on the same flange in the same model (the 16.8 mm lockbolt head, group `baseline`); the strict
0.3 mm (ours) is shown beside it.
Run: `.venv/bin/python -m sim.blindside_report [group ...]` (default: every group run).
"""

from __future__ import annotations

import argparse
import itertools
import json
from typing import Any

from sim.blindside_cases import F_400, F_RATED, RESULTS

SET_STRICT = 0.3  # a strict set limit [mm] (ours: a bonding feature's bite, README R2)
BASELINE = "lockbolt_head_d16.8"


def set_limit() -> float:
    """The set today's joint (16.8 mm head) takes at 1,621 N, estimated as for every case [mm]."""
    path = RESULTS / "blindside_baseline.json"
    if not path.exists():
        return SET_STRICT
    tr = next(r for r in json.loads(path.read_text())["cases"] if r["case"] == BASELINE)
    got = cross(tr["curve"]["f_n"], set_curve(tr["curve"]), F_RATED)
    if got is None:
        raise ValueError("baseline run did not reach 1,621 N")
    return round(got, 3)


EPS_F = 0.30


def cross(xs: list[float], ys: list[float], level: float) -> float | None:
    """ys where xs first reaches `level` (linear), None if it never does."""
    for (x0, y0), (x1, y1) in itertools.pairwise(zip(xs, ys, strict=True)):
        if x0 < level <= x1:
            return y0 + (level - x0) / (x1 - x0) * (y1 - y0)
    return None


def elastic(c: dict[str, list[float]]) -> tuple[float, float]:
    """(stiffness k, intercept u0) of the first, linear loading: the line u = u0 + F / k."""
    (u1, f1), (u2, f2) = list(zip(c["u_mm"], c["f_n"], strict=True))[:2]
    k = (f2 - f1) / (u2 - u1)
    return k, u1 - f1 / k


def set_curve(c: dict[str, list[float]]) -> list[float]:
    """Permanent set estimated along the curve: unloading parallel to the first, elastic line."""
    k, u0 = elastic(c)
    return [u - (u0 + f / k) for u, f in zip(c["u_mm"], c["f_n"], strict=True)]


def rows(group: str) -> list[dict[str, Any]]:
    data = json.loads((RESULTS / f"blindside_{group}.json").read_text())
    direct = direct_sets()
    out = []
    for tr in data["cases"]:
        if tr["kind"] != "travel":
            continue
        name, c = tr["case"], tr["curve"]
        row: dict[str, Any] = {"case": name, "inputs": data["inputs"].get(name, {})}
        row["peak_n"] = float(tr["peak_n"])
        row["peak_lower_bound"] = tr["limit"] in ("end of travel", "solver stopped")
        row["peak_limit"] = tr["limit"]
        row["last_u_mm"] = tr["last_u_mm"]
        row["fracture_n"] = cross(c["edge_strain"], c["f_n"], EPS_F)
        row["u_rated_mm"] = cross(c["f_n"], c["u_mm"], F_RATED)
        row["k_el_n_per_mm"] = elastic(c)[0]
        sc = set_curve(c)
        row["set_at"] = {f: cross(c["f_n"], sc, f) for f in (F_400, F_RATED)}
        for lim in (0.1, SET_STRICT, 0.5, SET_LIMIT):
            got = cross(sc, c["f_n"], lim)
            row[f"f_set_{lim}"] = (got, True) if got is not None else (max(c["f_n"]), False)
        row["direct"] = direct.get(name, [])
        fs, inside = row[f"f_set_{SET_LIMIT}"]
        if fs < row["peak_n"]:
            f, by_, lb = fs, "set", not inside
        else:
            f, by_, lb = row["peak_n"], "peak", row["peak_lower_bound"]
        row.update(limit_n=f, limit_by=by_, limit_lower_bound=lb)
        row["margin_rated"], row["margin_400"] = f / F_RATED, f / F_400
        out.append(row)
    return out


def direct_sets() -> dict[str, list[tuple[float, float, float]]]:
    """Direct unloading runs, any group: case -> [(force reached, set, travel)]."""
    out: dict[str, list[tuple[float, float, float]]] = {}
    for path in sorted(RESULTS.glob("blindside_*.json")):
        for r in json.loads(path.read_text())["cases"]:
            if r["kind"] != "cycles" or "f_max_n" not in r:
                continue
            for f, st, u in zip(r["f_max_n"], r["set_mm"], r["cycle_u_mm"], strict=True):
                if f is not None and st is not None:
                    out.setdefault(r["case"], []).append((f, st, u))
    return out


SET_LIMIT = 0.0  # set at main(): the R2 limit [mm]


def kn(v: float | None, ge: bool = False) -> str:
    return "-" if v is None else f"{'>= ' if ge else ''}{v / 1000:.2f}"


def table(group: str) -> str:
    head = (
        "| Case | Span mm | Outside slot mm2 | Peak kN (limit) | Edge fracture kN "
        "| Travel at 1.621 kN mm | Set after 1.216 / 1.621 kN mm "
        f"| Force at {SET_STRICT} / {SET_LIMIT} mm set kN | Joint limit kN (by) "
        "| Margin 1,621 / 1,216 N |\n"
        "|---|---|---|---|---|---|---|---|---|---|\n"
    )
    lines = []
    for r in rows(group):
        inp = r["inputs"]
        fr = r["fracture_n"]
        fr_s = kn(fr) if fr is not None else f"not by {r['last_u_mm']:.1f} mm"
        sv = " / ".join("-" if v is None else f"{v:.2f}" for v in r["set_at"].values())
        u = r["u_rated_mm"]
        lb = ">= " if r["limit_lower_bound"] else ""
        fs, inside = r[f"f_set_{SET_LIMIT}"]
        f3, in3 = r[f"f_set_{SET_STRICT}"]
        lines.append(
            f"| {r['case']} | {inp.get('span_mm', '-')} | {inp.get('area_outside_slot_mm2', '-')} "
            f"| {kn(r['peak_n'], r['peak_lower_bound'])} ({r['peak_limit']}) | {fr_s} "
            f"| {'-' if u is None else f'{u:.2f}'} | {sv} "
            f"| {kn(f3, not in3)} / {kn(fs, not inside)} "
            f"| {kn(r['limit_n'], r['limit_lower_bound'])} ({r['limit_by']}) "
            f"| {lb}{r['margin_rated']:.2f} / {lb}{r['margin_400']:.2f} |"
        )
    return head + "\n".join(lines) + "\n"


def checks(groups: list[str]) -> str:
    """Direct unloading runs against the elastic-unloading estimate, and the set-limit spread."""
    out = [
        "| Case | Force reached kN | Set, direct mm | Set, estimate mm | Force at 0.1 / 0.3 / "
        "0.5 mm set kN |",
        "|---|---|---|---|---|",
    ]
    for g in groups:
        if not (RESULTS / f"blindside_{g}.json").exists():
            continue
        for r in rows(g):
            spread = " / ".join(
                kn(r[f"f_set_{lim}"][0], not r[f"f_set_{lim}"][1]) for lim in (0.1, SET_STRICT, 0.5)
            )
            if not r["direct"]:
                continue
            data = json.loads((RESULTS / f"blindside_{g}.json").read_text())
            c = next(x["curve"] for x in data["cases"] if x["case"] == r["case"])
            sc = set_curve(c)
            for f, st, u in r["direct"]:
                est = cross(c["u_mm"], sc, u)
                e = "-" if est is None else f"{est:.3f}"
                out.append(f"| {r['case']} | {f / 1000:.2f} | {st:.3f} | {e} | {spread} |")
    return "\n".join(out) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("groups", nargs="*", default=["baseline", "families", "size", "sens", "pos"])
    ap.add_argument("--json", action="store_true", help="print the rows as JSON")
    a = ap.parse_args()
    global SET_LIMIT
    SET_LIMIT = set_limit()
    print(f"R2 set limit: {SET_LIMIT} mm (today's 16.8 mm head at 1,621 N)\n")
    for g in a.groups:
        if not (RESULTS / f"blindside_{g}.json").exists():
            continue
        if a.json:
            print(json.dumps(rows(g), indent=1, default=str))
        else:
            print(f"### {g}\n\n" + table(g))
    print("### direct unloading against the estimate\n\n" + checks(a.groups))


if __name__ == "__main__":
    main()
