"""Tables for sim/README.md ("Blind-side shapes") from sim/results/blindside_<group>.json.

Per case: the peak force (as sim/flange.py: fracture onset at the slot's edge, else the force
maximum; ">=" when the run ended with the force still rising), the force at which the slot's
edge reaches the fracture criterion, the permanent set after the travel cycles, the force at
which the set reaches SET_LIMIT, the joint limit (the lower of the peak and that force) and its
margin against 1,621 N and 1,216 N.
Run: `.venv/bin/python -m sim.blindside_report [group ...]` (default: every group run).
"""

from __future__ import annotations

import argparse
import itertools
import json
from typing import Any

from sim.blindside_cases import F_400, F_RATED, RESULTS

SET_LIMIT = 0.3  # permanent set the joint may take after unloading [mm] (ours: README, R2)
EPS_F = 0.30


def cross(xs: list[float], ys: list[float], level: float) -> float | None:
    """ys where xs first reaches `level` (linear), None if it never does."""
    for (x0, y0), (x1, y1) in itertools.pairwise(zip(xs, ys, strict=True)):
        if x0 < level <= x1:
            return y0 + (level - x0) / (x1 - x0) * (y1 - y0)
    return None


def force_at_set(cy: dict[str, Any], limit: float) -> tuple[float, bool]:
    """(force at which the set reaches `limit`, True if within the cycles; False: a lower bound)."""
    pairs = [(f, s) for f, s in zip(cy["f_max_n"], cy["set_mm"], strict=True) if s is not None]
    f = [0.0, *(p[0] for p in pairs)]
    s = [0.0, *(p[1] for p in pairs)]
    got = cross(s, f, limit)
    return (got, True) if got is not None else (f[-1], False)


def rows(group: str) -> list[dict[str, Any]]:
    data = json.loads((RESULTS / f"blindside_{group}.json").read_text())
    by: dict[str, dict[str, Any]] = {}
    for r in data["cases"]:
        by.setdefault(r["case"], {})[r["kind"]] = r
    out = []
    for name, k in by.items():
        tr, cy = k.get("travel"), k.get("cycles")
        if tr is None:
            continue
        c = tr["curve"]
        row: dict[str, Any] = {"case": name, "inputs": data["inputs"].get(name, {})}
        row["peak_n"] = float(tr["peak_n"])
        row["peak_lower_bound"] = tr["limit"] in ("end of travel", "solver stopped")
        row["peak_limit"] = tr["limit"]
        row["last_u_mm"] = tr["last_u_mm"]
        row["fracture_n"] = cross(c["edge_strain"], c["f_n"], EPS_F)
        row["u_rated_mm"] = cross(c["f_n"], c["u_mm"], F_RATED)
        row["sets"] = (
            {f: v for f, v in zip(cy["f_max_n"], cy["set_mm"], strict=True) if v is not None}
            if cy
            else {}
        )
        if cy and row["sets"]:
            fs, inside = force_at_set(cy, SET_LIMIT)
            row["f_set_n"], row["f_set_bracketed"] = fs, inside
            for lim in (0.1, 0.5):
                row[f"f_set_{lim}"] = force_at_set(cy, lim)
        fs = row.get("f_set_n", float("inf"))
        if fs < row["peak_n"]:
            f, by_, lb = fs, "set", not row["f_set_bracketed"]
        else:
            f, by_, lb = row["peak_n"], "peak", row["peak_lower_bound"]
        row.update(limit_n=f, limit_by=by_, limit_lower_bound=lb)
        row["margin_rated"], row["margin_400"] = f / F_RATED, f / F_400
        out.append(row)
    return out


def kn(v: float | None, ge: bool = False) -> str:
    return "-" if v is None else f"{'>= ' if ge else ''}{v / 1000:.2f}"


def table(group: str) -> str:
    head = (
        "| Case | Span mm | Outside slot mm2 | Peak kN (limit) | Edge fracture kN "
        "| Travel at 1.621 kN mm | Set after 1.216 / 1.621 kN mm "
        f"| Force at {SET_LIMIT} mm set kN | Joint limit kN (by) | Margin 1,621 / 1,216 N |\n"
        "|---|---|---|---|---|---|---|---|---|---|\n"
    )
    lines = []
    for r in rows(group):
        inp = r["inputs"]
        fr = r["fracture_n"]
        fr_s = kn(fr) if fr is not None else f"not by {r['last_u_mm']:.1f} mm"
        sets = sorted(r["sets"].items())
        sv = " / ".join(f"{s:.2f}" for _, s in sets[:2]) or "-"
        if len(sets) < 2:
            sv += " (1.621 kN not reached)" if sets else ""
        u = r["u_rated_mm"]
        lb = r["limit_lower_bound"]
        mg = f"{'>= ' if lb else ''}{r['margin_rated']:.2f} / {'>= ' if lb else ''}"
        lines.append(
            f"| {r['case']} | {inp.get('span_mm', '-')} | {inp.get('area_outside_slot_mm2', '-')} "
            f"| {kn(r['peak_n'], r['peak_lower_bound'])} ({r['peak_limit']}) | {fr_s} "
            f"| {'-' if u is None else f'{u:.2f}'} | {sv} "
            f"| {kn(r.get('f_set_n'), not r.get('f_set_bracketed', True))} "
            f"| {kn(r['limit_n'], lb)} ({r['limit_by']}) | {mg}{r['margin_400']:.2f} |"
        )
    return head + "\n".join(lines) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("groups", nargs="*", default=["families", "size", "sens"])
    ap.add_argument("--json", action="store_true", help="print the rows as JSON")
    a = ap.parse_args()
    for g in a.groups:
        if not (RESULTS / f"blindside_{g}.json").exists():
            continue
        if a.json:
            print(json.dumps(rows(g), indent=1, default=str))
        else:
            print(f"### {g}\n\n" + table(g))


if __name__ == "__main__":
    main()
