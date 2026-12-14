"""The named tooth-indentation cases behind sim/README.md "Bonding through anodising", in parallel.

Results go to sim/results/tooth_<group>.json (full force-depth curves and the crack-through point).
Run: `.venv/bin/python -m sim.tooth_cases <group> [--jobs N]`, group one of: meyer, ball, teeth,
sens. Each case is one single-threaded CalculiX process.
"""

from __future__ import annotations

import argparse
import json
import math
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, replace
from pathlib import Path
from typing import Any

from sim import tooth
from sim.tooth import CARBON, RIGID, STAINLESS, WC, Case, Oxide

RESULTS = Path(__file__).resolve().parent / "results"

# Published sphere test (Sey et al. 2026, Materials 19, 3957, sec. 3.3 and 4): 1/16 in WC-6Co ball,
# 800 N, anodised 6061-T6 with an 8.71 um layer: residual impression 1010.68 um wide, 170.58 um
# deep (cross-section), layer cracked and fragmented at the indent's edge.
BALL_TEST = {"load_n": 800.0, "width_um": 1010.68, "depth_um": 170.58, "ox_um": 8.71}
BALL = Case(
    name="ball",
    shape="ball",
    tip_r=1.5875 / 2,
    tooth=WC,
    ox_t=0.00871,
    n_ox=2,
    sub=tooth.AL6061_T6,
    sub_t=4.0,
    width=5.0,
    fine=1.0,
    h=0.04,
    tooth_w=0.75,
    tooth_h=0.5,
    travel=0.185,
    penalty=1e6,
    max_inc=0.02,
    unload=True,
)
SHAPES = {
    "pyramid": {"shape": "cone", "half_angle": 70.3},  # Vickers-equivalent cone (same area)
    "ridge90": {"shape": "ridge", "half_angle": 45.0},  # 90 deg knurl ridge, plane strain
}
METALS = {"stainless": STAINLESS, "carbon": CARBON}


def cases(group: str) -> list[tuple[str, Case]]:
    # 62.6 um of travel at 0.8 um steps: past the 50 um design depth, before the cost of each step
    # grows with the contact (a case took ~95 min to 80 um with four cases on four cores).
    base = Case(h=0.008, travel=0.0626, max_inc=0.0128)
    if group == "meyer":
        # Surface-to-surface contact and the full-integration tooth stop early on bare metal with a
        # rigid tooth; node-to-surface on the reduced-integration mesh runs through.
        m = replace(base, name="meyer", oxide=None, h=0.006, travel=0.06, max_inc=0.01)
        m = replace(m, contact="NODE TO SURFACE", tooth_full=False, tooth_grade=4.0)
        return [("pyramid_rigid_uncoated", m)]
    if group == "ball":
        return [("ball_load", BALL)]
    if group == "teeth":
        out = []
        for sk, sv in SHAPES.items():
            for mk, mv in METALS.items():
                for ox in (0.025, 0.010):
                    name = f"{sk}_{mk}_ox{round(ox * 1000)}"
                    n_ox = 4 if ox > 0.015 else 2
                    c = replace(base, name=name, tooth=mv, ox_t=ox, n_ox=n_ox, **sv)  # type: ignore[arg-type]
                    out.append((name, c))
        return out
    if group == "sens":
        c = replace(base, tooth=STAINLESS)
        return [
            ("oxide_E80", replace(c, name="se80", oxide=Oxide(e=80_000.0, eps_c=0.005))),
            ("oxide_eps_c0.008", replace(c, name="sec8", oxide=Oxide(eps_c=0.008))),
            ("rigid_tooth", replace(c, name="srig", tooth=RIGID)),
            ("tip_r0.010", replace(c, name="stip", tip_r=0.010)),
            ("mesh_h0.006", replace(c, name="smesh", h=0.006)),
        ]
    raise SystemExit(f"unknown group {group}")


def record(c: Case, o: tooth.Outcome) -> dict[str, Any]:
    d = asdict(c)
    d["tooth"], d["sub"] = c.tooth.name, c.sub.name

    def num(x: float) -> float | None:
        return None if math.isnan(x) else x

    return {
        "case": d,
        "complete": o.complete,
        "wall_s": o.wall_s,
        "rss_mib": o.rss_mib,
        "crack_depth_mm": num(o.crack_depth_mm),
        "crack_f_n": num(o.crack_f_n),
        "crack_r_mm": num(o.crack_r_mm),
        "residual_depth_mm": num(o.residual_depth_mm),
        "residual_d_mm": num(o.residual_d_mm),
        "travel_mm": o.travel_mm,
        "depth_mm": o.depth_mm,
        "f_n": o.f_n,
        "contact_r_mm": o.contact_r_mm,
        "bare_mm2": o.bare_mm2,
        "cracked": o.cracked,
    }


def _run(item: tuple[str, Case]) -> tuple[str, dict[str, Any]]:
    key, c = item
    o = tooth.solve(c)
    rec = record(c, o)
    return key, rec


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("group")
    ap.add_argument("--jobs", type=int, default=3)
    a = ap.parse_args()
    todo = cases(a.group)
    with ProcessPoolExecutor(a.jobs) as ex:
        res = dict(ex.map(_run, todo))
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / f"tooth_{a.group}.json").write_text(json.dumps(res, indent=1))
    for k, r in res.items():
        cd = r["crack_depth_mm"]
        print(
            f"{k}: {len(r['depth_mm'])} increments to {r['depth_mm'][-1] * 1e3:.1f} um, "
            f"F {r['f_n'][-1]:.1f} N; crack through "
            + (f"{cd * 1e3:.1f} um at {r['crack_f_n']:.1f} N" if cd else "none")
            + f"; complete {r['complete']}; {r['wall_s']:.0f} s"
        )


if __name__ == "__main__":
    main()
