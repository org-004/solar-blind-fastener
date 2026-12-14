"""Runs the pinned CalculiX solver (PaStiX by default; sim/install_ccx.sh) and reads its .dat."""

from __future__ import annotations

import os
import re
import resource
import subprocess
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
CCX_PASTIX = REPO / ".tools" / "ccx" / "bin" / "ccx"  # sim/install_ccx.sh: the default, PaStiX 6
CCX = REPO / ".tools" / "ccx-spooles" / "bin" / "ccx"  # install_ccx.sh spooles: CCX_SOLVER=spooles
CCX_FAST = REPO / ".tools" / "ccx-fast" / "bin" / "ccx"  # sim/install_ccx.sh fast: -O3, SPOOLES-MT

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


def fast_threads() -> int:
    """Solver threads asked for by the opt-in CCX_FAST=<n> (0 = off): SPOOLES-MT."""
    raw = os.environ.get("CCX_FAST", "")
    return int(raw) if raw.isdigit() else 0


def spooles_requested() -> bool:
    """True when CCX_SOLVER=spooles asks for the SPOOLES fallback instead of the PaStiX default."""
    return os.environ.get("CCX_SOLVER", "").lower() == "spooles"


def pastix_threads() -> int:
    """PaStiX threads: CCX_THREADS (older name CCX_PASTIX), default 1; 0 when PaStiX is not used."""
    if fast_threads() > 0 or spooles_requested():
        return 0
    for name in ("CCX_THREADS", "CCX_PASTIX"):
        raw = os.environ.get(name, "")
        if raw.isdigit() and int(raw) > 0:
            return int(raw)
    return 1


def deck_for_solver(deck: str) -> str:
    """With the PaStiX default, makes every `*STATIC` step name the PaStiX solver."""
    if pastix_threads() > 0:
        return deck.replace("*STATIC\n", "*STATIC,SOLVER=PASTIX\n")
    return deck


def ccx_path() -> Path:
    """The solver binary: .tools/ccx (PaStiX) by default; .tools/ccx-fast when CCX_FAST is set to a
    thread count; .tools/ccx-spooles when CCX_SOLVER=spooles (CCX_FAST wins when both are).

    Raises with the install command when it is missing.
    """
    if fast_threads() > 0:
        exe, hint = CCX_FAST, "fast"
    elif spooles_requested():
        exe, hint = CCX, "spooles"
    else:
        exe, hint = CCX_PASTIX, ""
    if not exe.exists():
        raise FileNotFoundError(f"{exe} missing: run sim/install_ccx.sh {hint}".rstrip())
    return exe


def solver_env(threads: int = 1) -> dict[str, str]:
    """The environment for the solver run: thread counts for the selected solver (see ccx_path)."""
    fast = fast_threads()
    if pastix_threads() > 0:  # PaStiX takes min(OMP_NUM_THREADS, CCX_NPROC_EQUATION_SOLVER) threads
        n = str(pastix_threads())  # (ccx itself is built without OpenMP; OpenBLAS stays at 1)
        return dict(
            os.environ, OMP_NUM_THREADS=n, OPENBLAS_NUM_THREADS="1", CCX_NPROC_EQUATION_SOLVER=n
        )
    if fast > 0:  # SPOOLES-MT threads only; OpenMP and OpenBLAS stay at 1
        return dict(
            os.environ,
            OMP_NUM_THREADS="1",
            OPENBLAS_NUM_THREADS="1",
            CCX_NPROC_EQUATION_SOLVER=str(fast),
        )
    return dict(os.environ, OMP_NUM_THREADS=str(threads), CCX_NPROC_EQUATION_SOLVER=str(threads))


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
        while (
            i < len(lines)
            and not _HEAD.match(lines[i])
            and "INCREMENT" not in lines[i]
            and "S T E P" not in lines[i]
        ):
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
    threads: int = 1,
    allow_partial: bool = False,
) -> Result:
    """Writes the deck, runs ccx on it, returns the parsed .dat.

    Raises if the solver failed, unless allow_partial: then the increments it converged are
    returned with complete=False (a pull-through run often stops once the sheet tears open).
    """
    exe = ccx_path()
    with tempfile.TemporaryDirectory() as tmp:
        work = keep if keep is not None else Path(tmp)
        work.mkdir(parents=True, exist_ok=True)
        (work / f"{name}.inp").write_text(deck_for_solver(deck))
        env = solver_env(threads)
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
