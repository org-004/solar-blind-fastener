"""Axisymmetric pull-through of a bulb (or head) from a thin aluminium sheet over a round hole.

The sheet (CAX8R, elastic-plastic, large strain) is clamped at radius `clamp_r`; an elastic steel
bulb with the rivet body through the hole is driven into it; contact is penalty node-to-surface
with Coulomb friction. The joint's peak force is the largest force before the true tangential
strain of the hole's edge first reaches `eps_f` (fracture onset at the edge, as in a hole-expansion
test), or the force maximum if that comes first (the bulb drawing through).
Deck units: mm, N, MPa. Run: `.venv/bin/python -m sim.pullthrough --help`.
"""

from __future__ import annotations

import argparse
import json
import math
import statistics
from collections.abc import Callable
from dataclasses import asdict, dataclass, field, replace
from typing import Protocol

from sim import ccx
from sim.materials import AL6063_T6, STEEL, Metal
from sim.mesh import Mesh2, graded, nset, surface

GAP = 0.005  # initial gap between the bulb and the sheet [mm], so contact starts closing
EdgeStrain = Callable[[dict[int, tuple[float, float, float]]], float]


@dataclass(frozen=True)
class Case:
    name: str = "round"
    t: float = 1.7  # sheet thickness [mm]
    hole_d: float = 6.8  # [mm]
    body_d: float = 6.6  # rivet body through the hole [mm]
    bulb_d: float = 10.0  # bearing diameter of the bulb or head [mm]
    edge_r: float = 1.0  # rounding of the bulb's bearing edge [mm]
    bulb_h: float = 2.0  # bulb height above the sheet [mm]
    clamp_r: float = 14.0  # sheet clamped at this radius [mm]
    sheet: Metal = AL6063_T6
    mu: float = 0.2  # friction coefficient, bulb on sheet
    eps_f: float = 0.30  # true tangential strain of the hole's edge at fracture onset
    travel: float = 5.0  # bulb travel [mm]
    nr: int = 60  # sheet elements along the radius
    nz: int = 4  # sheet elements through the thickness
    max_inc: float = 0.01  # largest step, fraction of travel
    penalty: float = 1e6  # contact pressure per overclosure [MPa/mm]
    contact: str = "SURFACE TO SURFACE"  # or "NODE TO SURFACE"


class Driven(Protocol):
    """What the step and the evaluation need of a case."""

    @property
    def travel(self) -> float: ...
    @property
    def eps_f(self) -> float: ...
    @property
    def max_inc(self) -> float: ...


@dataclass
class Outcome:
    case: Driven
    u_mm: list[float] = field(default_factory=list)
    f_n: list[float] = field(default_factory=list)
    edge: list[float] = field(default_factory=list)  # hole-edge tangential strain, true
    peak_n: float = 0.0
    peak_u_mm: float = 0.0
    limit: str = ""  # "fracture onset" or "force maximum" or "end of travel"
    wall_s: float = 0.0
    rss_mib: float = 0.0
    complete: bool = True


def deck(c: Case) -> str:
    m = Mesh2(order=2)
    rh, rs, rb, t = c.hole_d / 2, c.body_d / 2, c.bulb_d / 2, c.t
    if not rs < rh < rb < c.clamp_r:
        raise ValueError("need body < hole < bulb < clamp radius")
    # Sheet: radial grading from the hole (fine) to the clamp.
    sheet = m.block(
        lambda s, u: (rh + s * (c.clamp_r - rh), u * t), graded(c.nr, 12.0), graded(c.nz), "SHEET"
    )
    # Bulb: body below and through the sheet, then the head ring with a rounded bearing edge.
    tb = t + GAP  # bulb's underside
    zt = tb + c.bulb_h
    er = min(c.edge_r, 0.5 * (rb - rs))  # rounding stays clear of the body
    nzh = 3

    def zbot(r: float) -> float:
        x = r - (rb - er)
        return tb if x <= 0 else tb + er - math.sqrt(max(er**2 - x**2, 0.0))

    low = m.block(lambda s, u: (s * rs, -2.0 + u * (tb + 2.0)), graded(4), graded(8), "BULB")
    m.block(lambda s, u: (s * rs, tb + u * c.bulb_h), graded(4), graded(nzh), "BULB")
    nb = max(6, round((rb - rs) / 0.25))
    head = m.block(
        lambda s, u: (rs + s * (rb - rs), zbot(rs + s * (rb - rs)) * (1 - u) + zt * u),
        graded(nb),
        graded(nzh),
        "BULB",
    )
    tol = 1e-7
    slave = [(col[-1], 3) for col in sheet] + [(e, 4) for e in sheet[0]]
    master = [(col[0], 1) for col in head] + [(e, 2) for e in low[-1]]
    s0 = (
        "*HEADING\naxisymmetric pull-through\n"
        + m.deck("CAX8R")
        + nset("CLAMP", m.nodes_where(lambda r, z: abs(r - c.clamp_r) < tol))
        + nset("AXIS", m.nodes_where(lambda r, z: abs(r) < tol))
        + nset("HOLE", m.nodes_where(lambda r, z: abs(r - rh) < tol and z in (0.0, t)))
        + nset("DRIVE", m.nodes_where(lambda r, z: abs(z - zt) < tol))
        + surface("SSHEET", slave)
        + surface("SBULB", master)
        + c.sheet.card()
        + STEEL.card().split("*PLASTIC")[0]
        + f"*SOLID SECTION,ELSET=SHEET,MATERIAL={c.sheet.name}\n"
        + "*SOLID SECTION,ELSET=BULB,MATERIAL=STEEL\n"
        + contact(c.mu, c.penalty, c.contact)
        + "*BOUNDARY\nCLAMP,1,2\nAXIS,1,1\n"
    )
    return s0 + step(c, "DRIVE", 2)


def hoop(rh: float) -> EdgeStrain:
    """Axisymmetric hole edge: tangential strain ln(r / r0), the larger of the two faces."""

    def f(d: dict[int, tuple[float, float, float]]) -> float:
        return max(math.log((rh + u[0]) / rh) for u in d.values())

    return f


def contact(mu: float, penalty: float = 1e6, kind: str = "SURFACE TO SURFACE") -> str:
    """Penalty surface-to-surface contact (sheet slave) with Coulomb friction."""
    fr = f"*FRICTION\n{mu},{penalty / 50:g}\n" if mu > 0 else ""
    return (
        f"*CONTACT PAIR,INTERACTION=SI,TYPE={kind}\nSSHEET,SBULB\n"
        "*SURFACE INTERACTION,NAME=SI\n*SURFACE BEHAVIOR,PRESSURE-OVERCLOSURE=LINEAR\n"
        f"{penalty:g}\n" + fr
    )


def step(c: Driven, drive: str, dof: int) -> str:
    return (
        "*STEP,NLGEOM,INC=10000\n*STATIC\n"
        f"{c.max_inc / 2},1.0,1e-7,{c.max_inc}\n"
        f"*BOUNDARY\n{drive},{dof},{dof},{-c.travel}\n"
        f"*NODE PRINT,NSET={drive},TOTALS=ONLY\nRF\n"
        "*NODE PRINT,NSET=HOLE\nU\n*END STEP\n"
    )


def evaluate(
    c: Driven, res: ccx.Result, edge: EdgeStrain, dof: int = 2, scale: float = 1.0
) -> Outcome:
    """Force-travel curve and the peak force by the fracture-onset criterion."""
    out = Outcome(case=c, wall_s=res.wall_s, rss_mib=res.peak_rss_mib, complete=res.complete)
    strain = {time: edge(d) for time, d in res.disp.get("HOLE", [])}
    for time, total in res.totals["DRIVE"]:
        out.u_mm.append(time * c.travel)
        out.f_n.append(-total[dof - 1] * scale)
        out.edge.append(strain.get(time, 0.0))
    out.peak_n, out.peak_u_mm, out.limit = peak(out.u_mm, out.f_n, out.edge, c.eps_f, res.complete)
    return out


def smooth(f: list[float], half: int = 2) -> list[float]:
    """Running median over 2 * half + 1 increments: removes contact chatter near the maximum."""
    return [statistics.median(f[max(0, i - half) : i + half + 1]) for i in range(len(f))]


def peak(
    u: list[float], f: list[float], edge: list[float], eps_f: float, complete: bool = True
) -> tuple[float, float, str]:
    """(peak force, its travel, what limits it) on the smoothed curve."""
    fs = smooth(f)
    limit = "end of travel" if complete else "solver stopped"
    best, best_u, broke = 0.0, 0.0, False
    for i, (ui, fi, p) in enumerate(zip(u, fs, edge, strict=True)):
        if i >= len(fs) - 2 and not complete:
            break  # a stopped run's last increments have no full median window
        if p >= eps_f:
            p0 = edge[i - 1] if i else 0.0
            f0 = fs[i - 1] if i else 0.0
            u0 = u[i - 1] if i else 0.0
            w = (eps_f - p0) / (p - p0) if p > p0 else 1.0
            fx, ux = f0 + w * (fi - f0), u0 + w * (ui - u0)
            limit = "force maximum before fracture onset"
            if fx >= best:
                best, best_u, limit = fx, ux, "fracture onset"
            broke = True
            break
        if fi > best:
            best, best_u = fi, ui
    if not broke and fs and best > fs[-1] * 1.001:
        limit = "force maximum"
    return best, best_u, limit



def solve(c: Case) -> Outcome:
    res = ccx.run(deck(c), c.name, allow_partial=True)
    return evaluate(c, res, hoop(c.hole_d / 2), scale=ccx.AXI_FACTOR)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--t", type=float, default=1.7)
    ap.add_argument("--hole", type=float, default=6.8)
    ap.add_argument("--body", type=float, default=6.6)
    ap.add_argument("--bulb", type=float, default=10.0)
    ap.add_argument("--clamp", type=float, default=14.0)
    ap.add_argument("--mu", type=float, default=0.2)
    ap.add_argument("--eps-f", type=float, default=0.30)
    ap.add_argument("--travel", type=float, default=5.0)
    ap.add_argument("--curve", action="store_true", help="print the force-travel curve as JSON")
    a = ap.parse_args()
    c = replace(
        Case(),
        t=a.t,
        hole_d=a.hole,
        body_d=a.body,
        bulb_d=a.bulb,
        clamp_r=a.clamp,
        mu=a.mu,
        eps_f=a.eps_f,
        travel=a.travel,
    )
    o = solve(c)
    print(
        f"peak {o.peak_n:.0f} N at {o.peak_u_mm:.2f} mm ({o.limit}); last increment "
        f"{o.u_mm[-1]:.2f} mm, edge strain {o.edge[-1]:.3f}; wall {o.wall_s:.1f} s; "
        f"peak RSS {o.rss_mib:.0f} MiB"
    )
    if a.curve:
        print(
            json.dumps(
                {
                    "case": asdict(c) | {"sheet": c.sheet.name},
                    "u_mm": o.u_mm,
                    "f_n": o.f_n,
                    "edge": o.edge,
                }
            )
        )


if __name__ == "__main__":
    main()
