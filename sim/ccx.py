"""Runs the pinned CalculiX solver (sim/install_ccx.sh) on a deck and reads its .dat output."""

from __future__ import annotations

import math
import os
import re
import resource
import subprocess
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
CCX = REPO / ".tools" / "ccx" / "bin" / "ccx"

# CalculiX expands axisymmetric elements to a 2 degree wedge: forces it reports or takes are per
# 2 degrees, so a whole ring is 180 times the reported figure (checked on a pressure case).
AXI_FACTOR = 180.0


@dataclass
class Result:
    """What one solver run printed: totals of node sets and element values, per increment."""

    totals: dict[str, list[tuple[float, tuple[float, float, float]]]] = field(default_factory=dict)
    disp: dict[str, list[tuple[float, dict[int, tuple[float, float, float]]]]] = field(
        default_factory=dict
    )
    peeq: dict[str, list[tuple[float, float]]] = field(default_factory=dict)
    wall_s: float = 0.0
    cpu_s: float = 0.0
    peak_rss_mib: float = 0.0
    log: str = ""
    complete: bool = True  # False when the solver stopped early (allow_partial)


def default_threads() -> int:
    """Solver threads: SIM_THREADS if set, else the container's CPU quota, else min(cores, 4).

    nproc and /proc/loadavg are host-wide in an engineer's container, so the quota in
    /sys/fs/cgroup/cpu.max ("max 100000" means none) is read instead; with no quota the
    scheduler affinity is used, capped at 4 (SPOOLES stops scaling there).
    """
    env = os.environ.get("SIM_THREADS")
    if env:
        return max(1, int(env))
    try:
        quota, period = Path("/sys/fs/cgroup/cpu.max").read_text().split()[:2]
        if quota != "max":
            return max(1, math.ceil(int(quota) / int(period)))
    except (OSError, ValueError):
        pass
    return max(1, min(len(os.sched_getaffinity(0)), 4))


def ccx_path() -> Path:
    """The solver binary; raises with the install command when it is missing."""
    if not CCX.exists():
        raise FileNotFoundError(f"{CCX} missing: run sim/install_ccx.sh")
    return CCX


_HEAD = re.compile(
    r"^\s*(total force|displacements|equivalent plastic strain)[^\n]*?set (\S+)"
    r" and time\s+(\S+)",
    re.I,
)


def parse_dat(text: str) -> Result:
    """Reads totals (TOTALS=ONLY), nodal displacements and the max PEEQ per element set."""
    res = Result()
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        m = _HEAD.match(lines[i])
        if not m:
            i += 1
            continue
        kind, name, t = m.group(1).lower(), m.group(2).upper(), float(m.group(3))
        i += 1
        rows: list[list[str]] = []
        while i < len(lines) and not _HEAD.match(lines[i]) and "INCREMENT" not in lines[i]:
            parts = lines[i].split()
            if parts:
                rows.append(parts)
            i += 1
        if kind == "total force":
            v = tuple(float(x) for x in rows[0][:3])
            res.totals.setdefault(name, []).append((t, (v[0], v[1], v[2])))
        elif kind == "displacements":
            d = {int(r[0]): (float(r[1]), float(r[2]), float(r[3])) for r in rows}
            res.disp.setdefault(name, []).append((t, d))
        else:
            peak = max((float(r[2]) for r in rows), default=0.0)
            res.peeq.setdefault(name, []).append((t, peak))
    return res


def run(
    deck: str,
    name: str = "job",
    keep: Path | None = None,
    threads: int | None = None,
    allow_partial: bool = False,
) -> Result:
    """Writes the deck, runs ccx on it, returns the parsed .dat.

    Raises if the solver failed, unless allow_partial: then the increments it converged are
    returned with complete=False (a pull-through run often stops once the sheet tears open).
    """
    exe = ccx_path()
    threads = default_threads() if threads is None else threads
    with tempfile.TemporaryDirectory() as tmp:
        work = keep if keep is not None else Path(tmp)
        work.mkdir(parents=True, exist_ok=True)
        (work / f"{name}.inp").write_text(deck)
        env = dict(os.environ, OMP_NUM_THREADS=str(threads), CCX_NPROC_EQUATION_SOLVER=str(threads))
        t0 = time.monotonic()
        c0 = resource.getrusage(resource.RUSAGE_CHILDREN)
        proc = subprocess.run(
            [str(exe), name], cwd=work, env=env, capture_output=True, text=True, check=False
        )
        wall = time.monotonic() - t0
        c1 = resource.getrusage(resource.RUSAGE_CHILDREN)
        cpu = c1.ru_utime + c1.ru_stime - c0.ru_utime - c0.ru_stime
        log = proc.stdout + proc.stderr
        ok = proc.returncode == 0 and "*ERROR" not in log and "Job finished" in log
        dat = work / f"{name}.dat"
        if not ok and not (allow_partial and dat.exists()):
            tail = "\n".join(log.splitlines()[-15:])
            raise RuntimeError(f"ccx failed on {name} (rc {proc.returncode}):\n{tail}")
        res = parse_dat(dat.read_text())
        res.complete = ok
    res.wall_s = wall
    res.cpu_s = cpu
    res.peak_rss_mib = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 1024.0
    res.log = log
    return res
