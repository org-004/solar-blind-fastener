"""The named simulation cases behind sim/README.md, run in parallel.

Results go to sim/results/<group>.json.

Run: `.venv/bin/python -m sim.cases <group> [--jobs N]`, group one of: r3, r4, sens, flange,
slot_alt, s2s, d8, square.
Each case is one single-threaded CalculiX process; wall time and peak memory are kept per case.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import time
from collections.abc import Callable
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path
from typing import Any

from sim import flange, pullthrough
from sim.materials import (
    AL6005_T6,
    AL6063_T5,
    AL6063_T6_TYP,
    ETA_SHEET_A,
)

RESULTS = Path(__file__).resolve().parent / "results"

# R3: ETA-13/0255 Annex 28, BULB-TITE BT-C ALAL 6,3, pull-out from Al sheet Rm >= 165 MPa (class A),
# drilled hole <= 6.6 mm; characteristic Fo,Rk [kN] by sheet thickness (published, read 2026-12-14).
ETA_BT63_A = {0.5: 0.35, 0.7: 0.61, 0.8: 0.73, 0.9: 0.87, 1.0: 1.02}
ETA_BASE = replace(
    pullthrough.Case(),
    hole_d=6.6,
    body_d=6.3,
    bulb_d=10.0,
    clamp_r=20.0,
    sheet=ETA_SHEET_A,
    travel=6.0,
    contact="NODE TO SURFACE",
)
# R4 axisymmetric: 1/4 in class bulb on the 1.7 mm 6063-T6 flange, hole 6.8 (Auto-Bulb 6.63-6.91).
ROUND = replace(pullthrough.Case(), name="round", contact="NODE TO SURFACE", travel=6.0)

Job = tuple[str, Callable[[Any], pullthrough.Outcome], Any]


def jobs(group: str) -> list[Job]:
    p, f = pullthrough.solve, flange.solve
    if group == "r3":
        return [
            (f"eta_t{t}_d{d}", p, replace(ETA_BASE, name=f"e{i}{j}", t=t, bulb_d=d))
            for i, t in enumerate(ETA_BT63_A)
            for j, d in enumerate((8.0, 10.0))
        ]
    if group == "r4":
        return [
            ("round_d10", p, ROUND),
            ("round_d13_head", p, replace(ROUND, name="h13", bulb_d=13.0)),
            ("round_d8_eta_effective", p, replace(ROUND, name="d8", bulb_d=8.0)),
            ("round_d9", p, replace(ROUND, name="d9", bulb_d=9.0)),
            ("round_d11", p, replace(ROUND, name="d11", bulb_d=11.0)),
        ]
    if group == "sens":
        r = ROUND
        return [
            ("mu0.1", p, replace(r, name="s1", mu=0.1)),
            ("mu0.4", p, replace(r, name="s2", mu=0.4)),
            ("eps_f0.20", p, replace(r, name="s3", eps_f=0.2)),
            ("eps_f0.45", p, replace(r, name="s4", eps_f=0.45)),
            ("6063-T6_typical", p, replace(r, name="s5", sheet=AL6063_T6_TYP)),
            ("6063-T5_min", p, replace(r, name="s6", sheet=AL6063_T5)),
            ("6005-T6_min", p, replace(r, name="s7", sheet=AL6005_T6)),
            ("clamp_r10", p, replace(r, name="s8", clamp_r=10.0)),
            ("clamp_r20", p, replace(r, name="s9", clamp_r=20.0)),
            ("mesh_fine", p, replace(r, name="s10", nr=90, nz=6, max_inc=0.005)),
        ]
    if group == "flange":
        base = flange.Flange(travel=5.0, max_inc=0.02)
        return [
            ("flange_round6.8_d10", f, replace(base, name="fr", hole_l=6.8, hole_w=6.8)),
            ("flange_slot10x7_d10", f, replace(base, name="fs")),
            ("flange_slot10x7_d13_head", f, replace(base, name="fh", bulb_d=13.0)),
        ]
    if group == "square":  # 3D round hole, every edge clamped on a 28 mm square: vs axisymmetric
        sq = flange.Flange(travel=5.0, max_inc=0.02, hole_l=6.8, hole_w=6.8, length=14.0)
        return [("square28_round6.8_d10", f, replace(sq, name="q1", clamp_all=True))]
    if group == "s2s":  # round hole and head over the slot with the slot_alt contact settings
        b2 = flange.Flange(travel=5.0, max_inc=0.01, penalty=2e5, contact="SURFACE TO SURFACE")
        return [
            ("round6.8_d10_pen2e5_s2s", f, replace(b2, name="b1", hole_l=6.8, hole_w=6.8)),
            ("slot10x7_d13_head_pen2e5_s2s", f, replace(b2, name="b2", bulb_d=13.0)),
        ]
    if group == "d8":  # the R3-calibrated 8 mm effective bearing on the flange, round and slot
        b3 = flange.Flange(travel=5.0, max_inc=0.01, penalty=2e5, contact="SURFACE TO SURFACE")
        return [
            (
                "round6.8_d8_pen2e5_s2s",
                f,
                replace(b3, name="c1", hole_l=6.8, hole_w=6.8, bulb_d=8.0),
            ),
            ("slot10x7_d8_pen2e5_s2s", f, replace(b3, name="c2", bulb_d=8.0)),
        ]
    if group == "slot_alt":  # the slot runs again with softer contact, to get past where they stop
        base = flange.Flange(travel=5.0, max_inc=0.01, penalty=2e5)
        return [
            ("slot10x7_d10_pen2e5", f, replace(base, name="a1")),
            ("slot10x7_d10_pen2e5_s2s", f, replace(base, name="a2", contact="SURFACE TO SURFACE")),
            ("slot10x7_d13_head_pen2e5", f, replace(base, name="a3", bulb_d=13.0)),
        ]
    raise SystemExit(f"unknown group {group}")


def run_one(job: Job) -> dict[str, Any]:
    label, solve, case = job
    o = solve(case)
    return {
        "case": label,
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


def reevaluate(group: str) -> list[dict[str, Any]]:
    """Peaks recomputed from the stored curves (after a change to the peak's definition only)."""
    old = json.loads((RESULTS / f"{group}.json").read_text())
    cases = {label: case for label, _, case in jobs(group)}
    for r in old["cases"]:
        c = r["curve"]
        pk, pu, lim = pullthrough.peak(
            c["u_mm"], c["f_n"], c["edge_strain"], cases[r["case"]].eps_f, r["solver_complete"]
        )
        r.update(peak_n=round(pk, 1), peak_u_mm=round(pu, 3), limit=lim)
    rows: list[dict[str, Any]] = old["cases"]
    return rows


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("group")
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--reevaluate", action="store_true", help="recompute peaks from stored curves")
    a = ap.parse_args()
    todo = jobs(a.group)
    t0 = time.monotonic()
    if a.reevaluate:
        rows = reevaluate(a.group)
    else:
        with ProcessPoolExecutor(a.jobs) as ex:
            rows = list(ex.map(run_one, todo))
    commit = subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, check=False
    ).stdout.strip()
    RESULTS.mkdir(exist_ok=True)
    out = {
        "group": a.group,
        "commit_of_run": commit,
        "command": f".venv/bin/python -m sim.cases {a.group}",
        "wall_s_total": round(time.monotonic() - t0, 1),
        "peak_definition": "running median of 5 increments; edge-strain fracture onset",
        "simulated": True,
        "cases": rows,
    }
    (RESULTS / f"{a.group}.json").write_text(json.dumps(out, indent=1) + "\n")
    for r in rows:
        print(
            f"{r['case']:28s} peak {r['peak_n']:7.0f} N at {r['peak_u_mm']:5.2f} mm "
            f"({r['limit']}); wall {r['wall_s']:6.0f} s; RSS {r['peak_rss_mib']:.0f} MiB"
        )
    print(f"total wall {out['wall_s_total']:.0f} s")


if __name__ == "__main__":
    main()
