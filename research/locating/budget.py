"""Set-down error budget of a module's slot against the rail's hole, and the capture it implies.

Reads budget.csv beside this file (rows of kind "error" and "param"), combines the error terms
for three placing devices (worst case, root-sum-square and a seeded Monte Carlo), and prints the
95th and 99th percentile misalignment (lateral, along the rail, yaw, tilt), the capture range a
self-aligning feature must cover beyond the slot's own free play, and the lead-in geometry and
forces that passive-alignment theory (Whitney 1982) implies. Standard library only:
    python3 -I research/locating/budget.py
"""

from __future__ import annotations

import csv
import math
import random
from dataclasses import dataclass
from pathlib import Path

CSV_PATH = Path(__file__).with_name("budget.csv")
MODES = ("vision", "blind", "crew")
MODE_NAMES = {
    "vision": "robot with vision",
    "blind": "robot without vision",
    "crew": "crew by hand",
}
DIRECTIONS = ("lateral_mm", "along_mm", "yaw_deg", "tilt_deg")
SAMPLES = 50_000
SEED = 704
G = 9.81
ALPHAS_DEG = (15.0, 30.0, 45.0)
MUS = (0.1, 0.3, 0.5)


@dataclass(frozen=True)
class Term:
    """One error contribution: half-ranges per axis and its weight per placing device."""

    ident: str
    x_mm: float
    y_mm: float
    yaw_deg: float
    tilt_deg: float
    yaw_arms: str
    dist: str
    weights: dict[str, float]


@dataclass(frozen=True)
class Stats:
    """Combined misalignment in one direction for one placing device."""

    worst: float
    rss95: float
    rss99: float
    mc95: float
    mc99: float


def _num(text: str) -> float:
    return float(text) if text.strip() else 0.0


def load(path: Path = CSV_PATH) -> tuple[list[Term], dict[str, float]]:
    """Return the error terms and the named parameters of the CSV."""
    terms: list[Term] = []
    params: dict[str, float] = {}
    with path.open(newline="") as f:
        for row in csv.DictReader(f):
            if row["kind"] == "param":
                params[row["id"]] = float(row["x_mm"])
            elif row["kind"] == "error":
                terms.append(
                    Term(
                        ident=row["id"],
                        x_mm=_num(row["x_mm"]),
                        y_mm=_num(row["y_mm"]),
                        yaw_deg=_num(row["yaw_deg"]),
                        tilt_deg=_num(row["tilt_deg"]),
                        yaw_arms=row["yaw_arms"],
                        dist=row["dist"],
                        weights={m: _num(row["w_" + m]) for m in MODES},
                    )
                )
            else:
                raise ValueError(f"unknown kind {row['kind']!r} in {path}")
    return terms, params


def half_ranges(
    terms: list[Term], params: dict[str, float], mode: str, direction: str
) -> list[tuple[float, str]]:
    """Weighted half-ranges, with their distributions, acting in one direction at a hole.

    Yaw moves a hole by arm x yaw: every yaw term moves it laterally (arm P_ARM_X, the hole's
    offset along the rail); module and device yaw (yaw_arms "xy") also move it along the rail
    (arm P_ARM_Y). Rail yaw turns the rail about its centre and does not move its holes along it.
    """
    out: list[tuple[float, str]] = []
    for t in terms:
        w = t.weights[mode]
        yaw_rad = math.radians(t.yaw_deg)
        if direction == "lateral_mm":
            parts = [t.x_mm, params["P_ARM_X"] * yaw_rad]
        elif direction == "along_mm":
            parts = [t.y_mm, params["P_ARM_Y"] * yaw_rad if t.yaw_arms == "xy" else 0.0]
        elif direction == "yaw_deg":
            parts = [t.yaw_deg]
        else:
            parts = [t.tilt_deg]
        out.extend((w * p, t.dist) for p in parts if w * p > 0.0)
    return out


def combine(halves: list[tuple[float, str]], rng: random.Random) -> Stats:
    """Worst case, root-sum-square (normal) and Monte Carlo percentiles of |error|."""
    worst = sum(h for h, _ in halves)
    var = sum((h / math.sqrt(3.0) if d == "uniform" else h / 3.0) ** 2 for h, d in halves)
    sigma = math.sqrt(var)
    draws = []
    for _ in range(SAMPLES):
        e = 0.0
        for h, d in halves:
            e += rng.uniform(-h, h) if d == "uniform" else rng.gauss(0.0, h / 3.0)
        draws.append(abs(e))
    draws.sort()
    return Stats(
        worst=worst,
        rss95=1.960 * sigma,
        rss99=2.576 * sigma,
        mc95=draws[int(0.95 * SAMPLES)],
        mc99=draws[int(0.99 * SAMPLES)],
    )


def budget(terms: list[Term], params: dict[str, float]) -> dict[tuple[str, str], Stats]:
    """Stats for every placing device and direction, from one seeded generator."""
    rng = random.Random(SEED)
    return {
        (m, d): combine(half_ranges(terms, params, m, d), rng) for m in MODES for d in DIRECTIONS
    }


def free_play(params: dict[str, float], size: str) -> tuple[float, float]:
    """Offset of slot and rail hole a straight body still passes: (lateral, along the rail)."""
    body = params[size + "_BODY"]
    hole = (params[size + "_RAIL_HOLE"] - body) / 2.0
    lateral = (params[size + "_SLOT_W"] - body) / 2.0 + hole
    along = (params[size + "_SLOT_L"] - body) / 2.0 + hole
    return lateral, along


def capture(
    stats: dict[tuple[str, str], Stats], params: dict[str, float], mode: str, size: str
) -> tuple[float, float]:
    """Capture a self-aligning feature must add at the 99th percentile: (lateral, along)."""
    lat_free, along_free = free_play(params, size)
    return (
        max(0.0, stats[(mode, "lateral_mm")].mc99 - lat_free),
        max(0.0, stats[(mode, "along_mm")].mc99 - along_free),
    )


def insertion_force(f_lateral: float, alpha_deg: float, mu: float) -> float:
    """Axial force to drive a lateral force across a lead-in of half-angle alpha (from the axis).

    Quasi-static chamfer crossing (Whitney 1982): F_z = F_x tan(alpha + atan mu); infinite
    (the part sticks on the lead-in) when alpha + atan mu >= 90 deg.
    """
    angle = math.radians(alpha_deg) + math.atan(mu)
    if angle >= math.pi / 2.0:
        return math.inf
    return f_lateral * math.tan(angle)


def wedge_limit_deg(params: dict[str, float], size: str, mu: float) -> float:
    """Tilt above which two-point contact can wedge: theta > c / mu, c = (D - d) / D (Whitney)."""
    slot = params[size + "_SLOT_W"]
    c = (slot - params[size + "_BODY"]) / slot
    return math.degrees(c / mu)


def report(terms: list[Term], params: dict[str, float]) -> list[str]:
    """The printed lines."""
    stats = budget(terms, params)
    lines = ["R1 misalignment of slot to rail hole at set-down (|error|; mm or deg)"]
    lines.append("device                direction   worst  rss95  rss99   p95   p99")
    for m in MODES:
        for d in DIRECTIONS:
            s = stats[(m, d)]
            lines.append(
                f"{MODE_NAMES[m]:21s} {d:10s} {s.worst:6.2f} {s.rss95:6.2f} {s.rss99:6.2f}"
                f" {s.mc95:5.2f} {s.mc99:5.2f}"
            )
    lines.append("p95/p99: Monte Carlo, seed 704, 50000 draws; rss: normal on summed variances")
    lines.append("")
    lines.append("R3 capture beyond free play, at p99 (mm)")
    lines.append("device                size  free lat  free along  capture lat  capture along")
    for m in MODES:
        for size in ("M6", "M8"):
            lat_free, along_free = free_play(params, size)
            cap_lat, cap_along = capture(stats, params, m, size)
            lines.append(
                f"{MODE_NAMES[m]:21s} {size:4s} {lat_free:9.2f} {along_free:11.2f}"
                f" {cap_lat:12.2f} {cap_along:14.2f}"
            )
    lines.append("")
    weight = params["MODULE_KG"] * G
    corner = weight / 4.0
    lines.append("R3 lead-in for the M6 slot (radial capture R = larger of lateral and along)")
    lines.append("device                R mm   cone height mm at alpha 15 / 30 / 45 deg")
    for m in MODES:
        r = max(capture(stats, params, m, "M6"))
        heights = " / ".join(f"{r / math.tan(math.radians(a)):5.1f}" for a in ALPHAS_DEG)
        lines.append(f"{MODE_NAMES[m]:21s} {r:5.2f}  {heights}")
    lines.append(f"free height above the flange: {params['FREE_HEIGHT']:.0f} mm")
    lines.append("")
    f_corner = params["MU_RAIL"] * corner
    f_whole = params["MU_RAIL"] * weight
    lines.append(
        f"R3 seating force F_z = F_x tan(alpha + atan mu); module {weight:.0f} N,"
        f" corner share {corner:.1f} N"
    )
    lines.append(
        f"F_x: slide one corner on the rail {f_corner:.1f} N; slide the whole module"
        f" {f_whole:.1f} N (mu_rail {params['MU_RAIL']:.1f})"
    )
    lines.append("alpha  mu   F_z corner N  F_z whole N  lifts a corner from below?")
    for a in ALPHAS_DEG:
        for mu in MUS:
            fc = insertion_force(f_corner, a, mu)
            fw = insertion_force(f_whole, a, mu)
            lifts = "yes" if fw > corner else "no"
            lines.append(f"{a:5.0f} {mu:4.1f} {fc:12.1f} {fw:12.1f}  {lifts}")
    lines.append("")
    lines.append("R3 wedging: tilt limit c/mu (deg) against tilt p99")
    for size in ("M6", "M8"):
        limits = ", ".join(f"mu {mu:.1f}: {wedge_limit_deg(params, size, mu):.1f}" for mu in MUS)
        lines.append(f"{size}: {limits}")
    tilt99 = max(stats[(m, "tilt_deg")].mc99 for m in MODES)
    lines.append(f"largest tilt p99: {tilt99:.2f} deg")
    return lines


def main() -> None:
    terms, params = load()
    print("\n".join(report(terms, params)))


if __name__ == "__main__":
    main()
