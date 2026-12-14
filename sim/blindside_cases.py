"""The named blind-side cases behind sim/README.md ("Blind-side shapes"), run in parallel.

Each case runs twice: travel-driven to `travel` (peak force, fracture onset at the slot's edge),
then in travel cycles to the travels at which the first run reached CYCLES' forces (permanent set
after each). `--kind travel|cycles` runs one phase; the cycles read the travel run's curve.
Results go to
sim/results/blindside_<group>.json. Run: `.venv/bin/python -m sim.blindside_cases <group>
[--jobs N]`, group one of: families, size, sens, pos, baseline, setcheck.
"""

from __future__ import annotations

import argparse
import itertools
import json
import subprocess
import time
import zlib
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, replace
from pathlib import Path
from typing import Any

from sim import blindside
from sim.blindside import Blind
from sim.materials import AL6063_T5, AL6063_T6

RESULTS = Path(__file__).resolve().parent / "results"
# Per-fastener uplift (library mechanisms-and-fastening): 1.5 x test load, four fasteners.
F_RATED = 1621.0  # 790 / 1,400 mm spans [N]
F_400 = 1216.0  # 400 mm span [N]
UNLOAD_BY = 0.8  # each set run backs off this far after its load [mm]
CYCLES = (F_400, F_RATED, 1.2 * F_RATED, 1.5 * F_RATED)

# R1 families on the 1.7 mm 6063-T5 flange (T5 at EN 755-2 minimum: the weakest temper named).
BASE = Blind(sheet=AL6063_T5, t=1.7)
FAMILIES = {
    # bulbing rivet: a formed round bulb of twice the 6.6 mm body
    "round_d13.2": replace(BASE, shape="round", reach=6.6),
    # split-leg / tri-fold: three 4 mm legs to a 16 mm circle (the envelope's blind side)
    "legs3_w4_d16": replace(BASE, shape="legs", n_legs=3, arm_w=4.0, reach=8.0, angle=90.0),
    # toggle or folding wings opened across the slot: a 6 mm bar 16 mm long
    "bar_w6_l16_across": replace(BASE, shape="bar", arm_w=6.0, reach=8.0, angle=90.0),
    # hammerhead: passes lengthwise (9.6 x 6.6 in the 10 x 7 slot) and turns 90 degrees
    "hammer_w6.6_l9.6_across": replace(BASE, shape="bar", arm_w=6.6, reach=4.8, angle=90.0),
}


def group_cases(group: str) -> dict[str, Blind]:
    if group == "families":
        return FAMILIES
    if group == "size":  # the best family, smaller and larger footprints
        return {f"round_d{2 * r:g}": replace(BASE, shape="round", reach=r) for r in (5.5, 6.0, 7.0)}
    if group == "sens":
        # The R3 footprint (round, 13.2 mm), to 4 mm of travel (3.5 mm for the full model).
        b = replace(FAMILIES["round_d13.2"], travel=4.0, max_inc=0.0125)
        return {
            "round_d13.2_t1.5": replace(b, t=1.5),
            "round_d13.2_t2.0": replace(b, t=2.0),
            "round_d13.2_T6": replace(b, sheet=AL6063_T6),
            "round_d13.2_offset1.5": replace(b, offset=1.5, travel=3.5, max_inc=0.0143),
        }
    if group == "setcheck":  # direct unloading from 1,621 N, against the elastic estimate
        both = FAMILIES | group_cases("sens")
        return {k: both[k] for k in ("round_d13.2", "legs3_w4_d16", "round_d13.2_t1.5")}
    if group == "baseline":  # today's joint: the 1/4 in Huck BobTail's 16.8 mm head (published)
        b = replace(FAMILIES["round_d13.2"], reach=8.4, travel=3.0, max_inc=0.0167)
        return {"lockbolt_head_d16.8": b}
    if group == "pos":  # the body at one end of the slot, bounded in the half model: a 13 mm
        # slot puts both of the bulb's ends where the worse end of a 1.5 mm offset would be
        b = replace(FAMILIES["round_d13.2"], travel=3.0, max_inc=0.0167)
        return {"round_d13.2_slot13_end_bound": replace(b, hole_l=13.0)}
    raise SystemExit(f"unknown group {group}")


def targets(curve: dict[str, list[float]]) -> tuple[float, ...]:
    """Travels at which the rising curve first reaches each of CYCLES' forces (before the peak)."""
    out = []
    pts = list(zip(curve["f_n"], curve["u_mm"], strict=True))
    for f in CYCLES:
        for (f0, u0), (f1, u1) in itertools.pairwise(pts):
            if f0 < f <= f1:
                out.append(round(u0 + (f - f0) / (f1 - f0) * (u1 - u0), 4))
                break
    return tuple(out)


def merge(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """One row a case from the one-level runs, levels in order of travel."""
    by: dict[str, list[dict[str, Any]]] = {}
    for r in rows:
        by.setdefault(r["case"].split("@")[0], []).append(r)
    out = []
    for case, rs in by.items():
        rs.sort(key=lambda r: r["cycle_u_mm"][0])
        m: dict[str, Any] = {"case": case, "kind": "cycles", "unload_by_mm": UNLOAD_BY}
        for key in ("cycle_u_mm", "f_max_n", "set_mm", "edge_max"):
            m[key] = [r[key][0] if r[key] else None for r in rs]
        m["runs"] = [{k: v for k, v in r.items() if k not in ("case", "kind")} for r in rs]
        out.append(m)
    return out


def run(job: tuple[str, str, Blind]) -> dict[str, Any]:
    label, kind, b = job
    b = replace(b, name=f"{kind[0]}{zlib.crc32(label.encode()) % 10**6}")
    if kind == "travel":
        o = blindside.solve(b)
        return {
            "case": label,
            "kind": kind,
            "peak_n": round(o.peak_n, 1),
            "peak_u_mm": round(o.peak_u_mm, 3),
            "limit": o.limit,
            "max_edge_strain": round(max(o.edge, default=0.0), 3),
            "last_u_mm": round(o.u_mm[-1], 3) if o.u_mm else 0.0,
            "solver_complete": o.complete,
            "wall_s": round(o.wall_s, 1),
            "peak_rss_mib": round(o.rss_mib, 1),
            "curve": {
                "u_mm": [round(u, 4) for u in o.u_mm],
                "f_n": [round(v, 1) for v in o.f_n],
                "edge_strain": [round(v, 4) for v in o.edge],
            },
        }
    c = blindside.cycles(b)
    return {
        "case": label,
        "kind": kind,
        "cycle_u_mm": list(b.cycle_u),
        "f_max_n": [round(v, 1) for v in c.f_max],
        "set_mm": [round(v, 4) for v in c.set_mm],
        "edge_max": [round(v, 4) for v in c.edge_max],
        "u_hold_first_mm": round(c.u_hold_first, 4),
        "solver_complete": c.complete,
        "wall_s": round(c.wall_s, 1),
        "peak_rss_mib": round(c.rss_mib, 1),
        "curve": {
            "time": [round(v, 4) for v in c.curve_t],
            "u_mm": [round(v, 4) for v in c.curve_u],
            "f_n": [round(v, 1) for v in c.curve_f],
            "edge_strain": [round(v, 4) for v in c.curve_edge],
        },
    }


def describe(b: Blind) -> dict[str, Any]:
    d = asdict(b)
    d["sheet"] = b.sheet.name
    out, tot = blindside.bearing_area(b)
    d["area_outside_slot_mm2"] = round(out, 1)
    d["area_mm2"] = round(tot, 1)
    d["span_mm"] = round(2 * b.r_max(), 2)
    return d


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("group")
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--only", default="", help="comma list of case labels")
    ap.add_argument("--kind", default="both", choices=["both", "travel", "cycles"])
    ap.add_argument("--levels", default="", help="indices into CYCLES for the set runs, e.g. 1")
    a = ap.parse_args()
    a.levels = [int(v) for v in a.levels.split(",") if v] or None
    cases = group_cases(a.group)
    if a.only:
        cases = {k: v for k, v in cases.items() if k in a.only.split(",")}
    kinds = ("travel", "cycles") if a.kind == "both" else (a.kind,)
    path = RESULTS / f"blindside_{a.group}.json"
    t0 = time.monotonic()
    for kind in kinds:
        old = json.loads(path.read_text()) if path.exists() else {"cases": [], "inputs": {}}
        if kind == "travel":
            todo = [(k, kind, b) for k, b in cases.items()]
        else:
            curves = {
                r["case"]: r["curve"]
                for f in sorted(RESULTS.glob("blindside_*.json"))
                for r in json.loads(f.read_text())["cases"]
                if r["kind"] == "travel"
            }
            # One run a level (load, then back by unload_by): a run that stops on the way back
            # (the bulb dragging the hole's wall by friction) loses no other level.
            todo = [
                (f"{k}@{u}", kind, replace(b, cycle_u=(u,), unload_by=UNLOAD_BY))
                for k, b in cases.items()
                if k in curves
                for i, u in enumerate(targets(curves[k]))
                if a.levels is None or i in a.levels
            ]
        with ProcessPoolExecutor(a.jobs) as ex:
            rows = list(ex.map(run, todo))
        if kind == "cycles":
            rows = merge(rows)
        save(a.group, path, old, cases, kind, rows, time.monotonic() - t0)


def save(
    group: str,
    path: Path,
    old: dict[str, Any],
    cases: dict[str, Blind],
    kind: str,
    rows: list[dict[str, Any]],
    wall: float,
) -> None:
    commit = subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, check=False
    ).stdout.strip()
    RESULTS.mkdir(exist_ok=True)
    done = {r["case"] for r in rows}
    keep = [r for r in old["cases"] if not (r["kind"] == kind and r["case"] in done)]
    out = {
        "group": group,
        "commit_of_run": commit,
        "command": f".venv/bin/python -m sim.blindside_cases {group}",
        "wall_s_last_call": round(wall, 1),
        "simulated": True,
        "inputs": old.get("inputs", {}) | {k: describe(b) for k, b in cases.items()},
        "cases": keep + rows,
    }
    path.write_text(json.dumps(out, indent=1) + "\n")
    for r in rows:
        if r["kind"] == "travel":
            print(
                f"{r['case']:26s} peak {r['peak_n']:6.0f} N at {r['peak_u_mm']:.2f} mm "
                f"({r['limit']}); wall {r['wall_s']:.0f} s; RSS {r['peak_rss_mib']:.0f} MiB"
            )
        else:
            print(
                f"{r['case']:26s} forces {r['f_max_n']} set {r['set_mm']}; wall {r['wall_s']:.0f} s"
            )


if __name__ == "__main__":
    main()
