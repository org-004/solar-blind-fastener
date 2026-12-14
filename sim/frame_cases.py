"""Run 721's cases: the flange's boundary, today's lockbolt on each flange, one-part footprints.

The model is sim/blindside.py's. Run 712 clamped an 80 mm piece of flange along its outer edge;
here the flange is 200 mm long and the frame wall is modelled (`wall_h` > 0): a wall WALL_T thick
on the flange's outer strip, up to the laminate's channel WALL_H above the flange (library `parts`:
23 mm free above the flange), clamped there (the channel holds the laminate) or pinned (bound).

Groups (results in sim/results/frame_<group>.json, one row a case, written as each finishes):

- `boundary` (R1): the lockbolt's 16.8 mm head and run 712's 16 x 6 mm bar across the slot, on a
  200 mm flange clamped at its edge, with the wall clamped at its top, and with it pinned there;
- `length` (R1): the lockbolt's elastic stiffness against the flange's modelled length (short);
- `lockbolt` (R2): the lockbolt head on each flange, in the chosen model;
- `sweep` (R3): one-part footprints on 1.7 mm 6063-T5, in the chosen model;
- `flanges` (R4): run 712's bar and the best footprint on the other flanges.

Run: `.venv/bin/python -m sim.frame_cases <group> [<group> ...] [--jobs N] [--only a,b]`.
`CCX_FAST=1` (after `sim/install_ccx.sh fast`) runs each case at -O3 on one thread.
"""

from __future__ import annotations

import argparse
import json
import math
import subprocess
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import replace
from pathlib import Path
from typing import Any

from sim.blindside import Blind
from sim.blindside_cases import describe, run
from sim.materials import AL6063_T5, AL6063_T6, SLEEVE_HARD, SLEEVE_STEEL

RESULTS = Path(__file__).resolve().parent / "results"

WALL_T = 1.7  # frame wall thickness [mm] (ours: not published; equal to the flange)
WALL_H = 23.0  # wall from the flange's top to the laminate's channel [mm] (library `parts`)
FILLET = 1.0  # wall-to-flange fillet radius [mm] (ours)
FREE_ABOVE = 23.0  # free height above the flange under the laminate [mm] (library `parts`)
TRAVEL = 4.0  # [mm]
DU_MAX, DU_FIRST = 0.1, 0.025  # largest and first travel increment [mm] (712's first: 0.025)
HALF_L = 200.0  # modelled flange from the slot's centre each way: 400 mm (group `length`)


def steps_for(b: Blind, travel: float, du: float = DU_MAX) -> Blind:
    """Travel and its increments: at most du, the first DU_FIRST [mm]."""
    return replace(b, travel=travel, max_inc=du / travel, first_inc=DU_FIRST / travel)


# The chosen model (R1): 400 mm of flange, the wall modelled and clamped at the channel.
EDGE = steps_for(Blind(sheet=AL6063_T5, t=1.7, length=HALF_L, n_far=12), TRAVEL)
MODEL = replace(EDGE, wall_h=WALL_H, wall_t=WALL_T)

# Huck BobTail 1/4 in head, 16.8 mm (published), to 3 mm in 0.05 mm steps (at 0.1 mm the wall
# model's run stopped at 0.65 mm; run 712 ran it to 3 mm in 0.05 mm steps).
LOCKBOLT = steps_for(replace(MODEL, shape="round", reach=8.4), 3.0, 0.05)
BAR712 = replace(MODEL, shape="bar", arm_w=6.0, reach=8.0, angle=90.0)  # 712's 16 x 6 across


def bar(length: float, across: bool) -> Blind:
    """Two legs folded from a slit sleeve: 6 mm wide, `length` tip to tip."""
    return replace(BAR712, reach=length / 2, angle=90.0 if across else 0.0)


def cross(along: float, across: float) -> Blind:
    """Four legs from a sleeve slit in four (4.5 mm wide: a quarter of the 6.6 mm tube's chord)."""
    return replace(
        MODEL, shape="legs", n_legs=4, arm_w=4.5, angle=0.0, reach=along / 2, reach_y=across / 2
    )


FLANGES = {  # R2: name -> (thickness, temper)
    "t1.5_T5": (1.5, AL6063_T5),
    "t1.7_T5": (1.7, AL6063_T5),
    "t2.0_T5": (2.0, AL6063_T5),
    "t1.7_T6": (1.7, AL6063_T6),
}

SWEEP = {  # R3, on 1.7 mm 6063-T5
    "bar_l16_across": bar(16.0, True),
    "bar_l20_across": bar(20.0, True),
    "bar_l22_across": bar(22.0, True),  # the longest that fits across (24 does not: fit())
    "bar_l16_along": bar(16.0, False),
    "bar_l20_along": bar(20.0, False),
    "bar_l24_along": bar(24.0, False),
    "cross4_l24x22": cross(24.0, 22.0),
}
SWEEP_UNRUN = {"bar_l24_across": bar(24.0, True)}  # fails the fit: shown, not run
BEST = "bar_l22_across"  # R4's best one-part footprint, chosen from the sweep (README)
BEST_LEGS = "bar_l22_across"  # the best with legs that bend (README)
# A folded leg: two layers of the sleeve's ~1.2 mm wall (ours, 1/4 in body over its pin), not
# bonded, bend as one plate 1.2 x sqrt(2) = 1.7 mm thick (equal plastic moment).
LEG_T = 1.7


def deformable(b: Blind) -> Blind:
    return replace(b, leg_metal=SLEEVE_STEEL, bulb_h=LEG_T)


def on(b: Blind, flange: str) -> Blind:
    t, sheet = FLANGES[flange]
    travel = b.travel + (1.0 if t < 1.6 else 0.0)  # the thin flange needs more travel
    return steps_for(replace(b, t=t, sheet=sheet), travel, b.max_inc * b.travel)


def group_cases(group: str) -> dict[str, Blind]:
    if group == "boundary":
        lb, br = LOCKBOLT, BAR712
        return {
            "lockbolt_L400_edge": replace(lb, wall_h=0.0),
            "bar_l16_across_L400_edge": replace(br, wall_h=0.0),
            "lockbolt_L400_wall": lb,
            "bar_l16_across_L400_wall": br,
            "lockbolt_L400_wallpin": replace(lb, wall_top="pinned"),
            "bar_l16_across_L400_wallpin": replace(br, wall_top="pinned"),
        }
    if group == "length":  # elastic stiffness: 0.1 mm of travel in 4 increments
        out = {}
        for half in (40.0, 70.0, 100.0, 150.0, 200.0, 300.0):
            b = replace(LOCKBOLT, length=half, travel=0.1, max_inc=0.25)
            out[f"lockbolt_L{2 * half:g}_wall_elastic"] = b
        for half, nf in ((100.0, 20), (200.0, 20)):  # a finer mesh along the flange
            b = replace(LOCKBOLT, length=half, n_far=nf, travel=0.1, max_inc=0.25)
            out[f"lockbolt_L{2 * half:g}_wall_elastic_far{nf}"] = b
        return out
    if group == "lockbolt":  # 1.7 mm T5 is group boundary's lockbolt_L400_wall
        return {f"lockbolt_{k}": on(LOCKBOLT, k) for k in FLANGES if k != "t1.7_T5"}
    if group == "sweep":  # bar_l16_across is group boundary's bar_l16_across_L400_wall
        return {k: b for k, b in SWEEP.items() if k != "bar_l16_across"}
    if group == "flanges":
        out = {}
        for k in FLANGES:
            if k == "t1.7_T5":
                continue
            out[f"bar_l16_across_{k}"] = on(BAR712, k)
            out[f"{BEST}_{k}"] = on(SWEEP[BEST], k)
        return out
    if group == "legs":  # the sweep's footprints with legs that bend (sleeve steel)
        out = {
            f"{k}_legs": deformable(SWEEP[k])
            for k in ("bar_l22_across", "bar_l20_across", "cross4_l24x22")
        }
        # Bounds: legs twice as strong (a hardened or cold-worked stainless sleeve; ours), and
        # the two layers acting as one 2.4 mm plate (twice the plastic moment)
        out["bar_l22_across_legs_hard"] = replace(out["bar_l22_across_legs"], leg_metal=SLEEVE_HARD)
        out["bar_l22_across_legs_thick"] = replace(out["bar_l22_across_legs"], bulb_h=2.4)
        return out
    if group == "flanges_legs":  # R4: the best footprint with legs that bend, on each flange
        return {
            f"{BEST_LEGS}_legs_{k}": on(deformable(SWEEP[BEST_LEGS]), k)
            for k in FLANGES
            if k != "t1.7_T5"
        }
    raise SystemExit(f"unknown group {group}")


def fit(b: Blind) -> dict[str, Any]:
    """Whether the footprint passes the slot, fits the frame's cavity and deploys (R3)."""
    rx, ry = b.extent()
    rs = b.body_d / 2
    wall_side = b.width / 2 - WALL_T - FILLET  # from the slot's centre to the fillet's toe
    free_side = b.width / 2  # to the flange's free edge
    # A leg folded from a sleeve strip reaches half the strip's length beyond the body; before
    # setting, the strip stands that length (twice the leg) plus ~2 mm of mandrel head (ours).
    leg = max(rx, ry) - rs
    stand = 2 * leg + 2.0
    return {
        "reach_along_mm": round(rx, 2),
        "reach_across_mm": round(ry, 2),
        "passes_slot": b.body_d <= b.hole_w - 0.4 + 1e-9,  # the sleeve, 6.6 in the 7.0 slot
        "clear_of_wall_mm": round(wall_side - ry, 2),
        "clear_of_free_edge_mm": round(free_side - ry, 2),
        "stands_above_flange_mm": round(stand, 1),
        "fits": ry <= wall_side + 1e-9 and stand <= FREE_ABOVE,
    }


def run_case(job: tuple[str, Blind]) -> dict[str, Any]:
    """A travel run; one that stops short of the peak gate runs again at half the increment
    (up to twice), and the run that got furthest is kept."""
    label, b = job
    best: dict[str, Any] | None = None
    for k in range(3):
        bk = replace(b, max_inc=b.max_inc / 2**k)
        row = run((label, "travel", bk)) | {"du_max_mm": round(bk.max_inc * bk.travel, 4)}
        if best is None or row["last_u_mm"] > best["last_u_mm"]:
            best = row
        if row["solver_complete"] or max(row["curve"]["f_n"], default=0.0) >= 1.2 * 1621.0:
            break
    assert best is not None
    return best


def save(group: str, cases: dict[str, Blind], row: dict[str, Any]) -> None:
    path = RESULTS / f"frame_{group}.json"
    old = json.loads(path.read_text()) if path.exists() else {"cases": [], "inputs": {}}
    commit = subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, check=False
    ).stdout.strip()
    inputs = old.get("inputs", {})
    for k, b in cases.items():
        inputs[k] = describe(b) | {"fit": fit(b)}
    out = {
        "group": group,
        "commit_of_run": commit,
        "command": f".venv/bin/python -m sim.frame_cases {group}",
        "simulated": True,
        "inputs": inputs,
        "cases": [r for r in old["cases"] if r["case"] != row["case"]] + [row],
    }
    path.write_text(json.dumps(out, indent=1) + "\n")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("groups", nargs="+")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--only", default="", help="comma list of case labels")
    a = ap.parse_args()
    todo: list[tuple[str, str, Blind]] = []
    for g in a.groups:
        for k, b in group_cases(g).items():
            if not a.only or k in a.only.split(","):
                todo.append((g, k, b))
    if a.only:  # in the order given
        order = a.only.split(",")
        todo.sort(key=lambda j: order.index(j[1]))
    t0 = time.monotonic()
    with ProcessPoolExecutor(a.jobs) as ex:
        futs = {ex.submit(run_case, (k, b)): (g, k) for g, k, b in todo}
        for fu in as_completed(futs):
            g, k = futs[fu]
            row = fu.result()
            save(g, group_cases(g), row)
            mins = (time.monotonic() - t0) / 60
            fmax = max(row["curve"]["f_n"], default=math.nan)
            print(
                f"[{mins:5.1f} min] {g}/{k}: peak {row['peak_n']:.0f} N ({row['limit']}), "
                f"max {fmax:.0f} N at {row['last_u_mm']} mm, wall {row['wall_s']:.0f} s, "
                f"RSS {row['peak_rss_mib']:.0f} MiB",
                flush=True,
            )


if __name__ == "__main__":
    main()
