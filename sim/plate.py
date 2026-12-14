"""Closed-form check: a clamped circular plate under a ring load, CalculiX against plate theory.

Deck units: mm, N, MPa. Run: `.venv/bin/python -m sim.plate` (prints both figures and the difference).
"""

from __future__ import annotations

import argparse
import math
from dataclasses import dataclass

from sim import ccx
from sim.mesh import Mesh2, graded, nset, surface


@dataclass(frozen=True)
class Plate:
    a: float = 40.0  # plate radius, clamped at r = a [mm]
    t: float = 1.7  # thickness [mm] (the frame flange's)
    b1: float = 5.0  # loaded annulus, inner radius [mm]
    b2: float = 6.0  # loaded annulus, outer radius [mm]
    load: float = 100.0  # total load on the annulus [N]
    e: float = 69_500.0  # Young's modulus [MPa] (6063)
    nu: float = 0.33
    nr: int = 80  # elements along the radius
    nz: int = 4  # elements through the thickness
    etype: str = "CAX8R"


def closed_form(p: Plate, n: int = 2000) -> tuple[float, float]:
    """Centre deflection [mm]: (Kirchhoff, Kirchhoff + transverse shear), integrated over the annulus.

    A ring load P at radius b on a plate clamped at r = a deflects the centre by
    P / (8 pi D) * ((a^2 - b^2) / 2 + b^2 ln(b / a)) (Maxwell reciprocity with the clamped plate's
    central-load deflection, Timoshenko & Woinowsky-Krieger 1959, sec. 19); the shear term of
    Mindlin plate theory adds P ln(a / b) / (2 pi k G t), k = 5/6.
    """
    d = p.e * p.t**3 / (12 * (1 - p.nu**2))
    g = p.e / (2 * (1 + p.nu))
    q = p.load / (math.pi * (p.b2**2 - p.b1**2))  # pressure on the annulus
    wk = ws = 0.0
    h = (p.b2 - p.b1) / n
    for i in range(n):
        r = p.b1 + (i + 0.5) * h
        dp = q * 2 * math.pi * r * h
        wk += dp / (8 * math.pi * d) * ((p.a**2 - r**2) / 2 + r**2 * math.log(r / p.a))
        ws += dp * math.log(p.a / r) / (2 * math.pi * (5 / 6) * g * p.t)
    return wk, wk + ws


def deck(p: Plate) -> str:
    m = Mesh2(order=2 if p.etype.startswith("CAX8") else 1)
    # Radial breaks at the annulus so its edges fall on nodes.
    spans = [(0.0, p.b1), (p.b1, p.b2), (p.b2, p.a)]
    counts = [max(2, round(p.nr * (r1 - r0) / p.a)) for r0, r1 in spans]
    tz = graded(p.nz)
    top: list[tuple[int, int]] = []
    for (r0, r1), n in zip(spans, counts, strict=True):

        def f(s: float, u: float, r0: float = r0, r1: float = r1) -> tuple[float, float]:
            return r0 + s * (r1 - r0), u * p.t

        grid = m.block(f, graded(n), tz, "PLATE")
        if r0 == p.b1:
            top = [(col[-1], 3) for col in grid]
    tol = 1e-9
    clamp = m.nodes_where(lambda r, z: abs(r - p.a) < tol)
    axis = m.nodes_where(lambda r, z: abs(r) < tol)
    centre = m.nodes_where(lambda r, z: abs(r) < tol and abs(z - p.t / 2) < 1e-6)
    q = p.load / (math.pi * (p.b2**2 - p.b1**2))
    return (
        "*HEADING\nclamped circular plate, ring load\n"
        + m.deck(p.etype)
        + nset("CLAMP", clamp)
        + nset("AXIS", axis)
        + nset("CENTRE", centre)
        + surface("LOADED", top)
        + f"*MATERIAL,NAME=AL\n*ELASTIC\n{p.e},{p.nu}\n"
        + "*SOLID SECTION,ELSET=EALL,MATERIAL=AL\n"
        + "*BOUNDARY\nCLAMP,1,2\nAXIS,1,1\n"
        + "*STEP\n*STATIC\n"
        + f"*DLOAD\nLOADED,P3,{q:.9g}\n"  # face 3 is the top face; positive pressure pushes down
        + "*NODE PRINT,NSET=CENTRE\nU\n*NODE PRINT,NSET=CLAMP,TOTALS=ONLY\nRF\n*END STEP\n"
    )


@dataclass(frozen=True)
class Check:
    fe_mm: float
    kirchhoff_mm: float
    mindlin_mm: float
    reaction_n: float
    wall_s: float

    @property
    def diff(self) -> float:
        """FE against the Mindlin closed form, as a fraction."""
        return self.fe_mm / self.mindlin_mm - 1.0


def check(p: Plate | None = None) -> Check:
    p = p or Plate()
    res = ccx.run(deck(p), "plate")
    _, disp = res.disp["CENTRE"][-1]
    w = -next(iter(disp.values()))[1]
    _, rf = res.totals["CLAMP"][-1]
    wk, wm = closed_form(p)
    return Check(w, wk, wm, rf[1] * ccx.AXI_FACTOR, res.wall_s)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--etype", default="CAX8R")
    ap.add_argument("--nr", type=int, default=80)
    ap.add_argument("--nz", type=int, default=4)
    a = ap.parse_args()
    c = check(Plate(etype=a.etype, nr=a.nr, nz=a.nz))
    print(f"centre deflection FE {c.fe_mm:.5f} mm; Kirchhoff {c.kirchhoff_mm:.5f} mm; "
          f"Mindlin {c.mindlin_mm:.5f} mm; FE/Mindlin - 1 = {100 * c.diff:+.2f} %; "
          f"clamp reaction {c.reaction_n:.2f} N; wall {c.wall_s:.2f} s")


if __name__ == "__main__":
    main()
