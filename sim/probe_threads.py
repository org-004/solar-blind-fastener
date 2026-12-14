"""Times one 3D `square` case (sim/cases.py) under a solver build and thread settings (run 718).

Usage: .venv/bin/python -m sim.probe_threads --travel 1.0 --solver .tools/ccx-fast --nproc 2
The increment size in mm is the full case's (0.02 of 5 mm = 0.1 mm), whatever the travel.
Prints one JSON line: wall, CPU, peak memory, increments, iterations, cutbacks, peak force, travel.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import resource
import subprocess
import time
from dataclasses import replace
from pathlib import Path

from sim import flange, pullthrough
from sim.ccx import REPO, parse_dat
from sim.mesh import Mesh3


def run(
    travel: float,
    solver: Path,
    nproc: int,
    omp: int,
    keep: Path,
    prof: str = "",
    deck_solver: str = "",
    slot: bool = False,
) -> dict[str, object]:
    sq = flange.Flange(travel=5.0, max_inc=0.02, hole_l=6.8, hole_w=6.8, length=14.0)
    case = replace(sq, name="q1", clamp_all=True, travel=travel, max_inc=0.02 * 5.0 / travel)
    if slot:  # the 10 x 7 slot, 10 mm bulb flange case of `sim.cases flange` (second 3D model)
        fs = flange.Flange(travel=5.0, max_inc=0.02)
        case = replace(fs, name="q1", travel=travel, max_inc=0.02 * 5.0 / travel)
    m = Mesh3()
    text = flange.deck(case, m)
    if deck_solver:  # e.g. PASTIX: *STATIC,SOLVER=PASTIX (the case's own deck is not touched)
        text = text.replace("*STATIC\n", f"*STATIC,SOLVER={deck_solver}\n")
    keep.mkdir(parents=True, exist_ok=True)
    (keep / "q1.inp").write_text(text)
    env = dict(os.environ, OMP_NUM_THREADS=str(omp), OPENBLAS_NUM_THREADS=str(omp))
    env["CCX_NPROC_EQUATION_SOLVER"] = str(nproc)
    cmd = [str(solver.resolve() / "bin" / "ccx"), "q1"]
    if prof:
        env["LD_PRELOAD"] = "/usr/lib/aarch64-linux-gnu/libprofiler.so.0"
        env["CPUPROFILE"] = prof
        env["CPUPROFILE_FREQUENCY"] = "100"
    l0 = Path("/proc/loadavg").read_text().split()[0]
    t0 = time.monotonic()
    c0 = resource.getrusage(resource.RUSAGE_CHILDREN)
    p = subprocess.run(cmd, cwd=keep, env=env, capture_output=True, text=True, check=False)
    wall = time.monotonic() - t0
    c1 = resource.getrusage(resource.RUSAGE_CHILDREN)
    log = p.stdout + p.stderr
    (keep / "q1.log").write_text(log)
    res = parse_dat((keep / "q1.dat").read_text())
    edge = flange.edge_strain(m, case)
    out = pullthrough.evaluate(case, res, edge, dof=3, scale=2.0)
    sta = [ln for ln in (keep / "q1.sta").read_text().splitlines() if re.match(r"\s+\d+\s+\d+", ln)]
    incs = len({ln.split()[1] for ln in sta})
    iters = sum(int(ln.split()[3]) for ln in sta)
    cuts = sum(1 for ln in sta if ln.split()[2].endswith("U"))  # attempts that did not converge
    return {
        "travel": travel,
        "solver": solver.name,
        "nproc": nproc,
        "omp": omp,
        "deck_solver": deck_solver or "default",
        "wall_s": round(wall, 1),
        "cpu_s": round(c1.ru_utime + c1.ru_stime - c0.ru_utime - c0.ru_stime, 1),
        "peak_rss_mib": round(resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 1024, 0),
        "increments": incs,
        "iterations": iters,
        "cutbacks": cuts,
        "complete": p.returncode == 0 and "Job finished" in log,
        "last_u_mm": round(out.u_mm[-1], 3) if out.u_mm else 0.0,
        "force_end_n": round(out.f_n[-1], 1) if out.f_n else 0.0,
        "peak_n": round(out.peak_n, 1),
        "peak_u_mm": round(out.peak_u_mm, 3),
        "nproc_host": os.cpu_count(),
        "load_before": l0,
        "load_after": Path("/proc/loadavg").read_text().split()[0],
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--travel", type=float, default=1.0)
    ap.add_argument("--solver", type=Path, default=REPO / ".tools" / "ccx")
    ap.add_argument("--nproc", type=int, default=1)
    ap.add_argument("--omp", type=int, default=1)
    ap.add_argument("--keep", type=Path, default=Path("/tmp/probe"))
    ap.add_argument("--prof", default="")
    ap.add_argument("--slot", action="store_true", help="the slot flange case instead of square")
    ap.add_argument("--deck-solver", default="", help="ccx SOLVER= value, e.g. PASTIX")
    a = ap.parse_args()
    print(
        json.dumps(run(a.travel, a.solver, a.nproc, a.omp, a.keep, a.prof, a.deck_solver, a.slot))
    )


if __name__ == "__main__":
    main()
