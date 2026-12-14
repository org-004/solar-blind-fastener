"""3D pull-through of a bulb from a module frame's flange over a round hole or a slot (C3D20R).

Half model about the plane x = 0 (x runs along the frame, y across the flange). The flange is
`width` wide, clamped along the frame wall at y = -width/2 and free at y = +width/2, and runs
`length` from the hole's centre each way; the hole or the slot (long axis along x) is centred.
The bulb and the rivet body are elastic steel, driven into the flange's top face; contact,
material, failure criterion and peak force are as in sim/pullthrough.py.
Deck units: mm, N, MPa. Run: `.venv/bin/python -m sim.flange --help`.
"""

from __future__ import annotations

import argparse
import itertools
import math
from collections.abc import Callable
from dataclasses import dataclass, replace

from sim import ccx
from sim.materials import AL6063_T6, STEEL, Metal
from sim.mesh import Mesh2, Mesh3, graded, nset, surface
from sim.pullthrough import GAP, EdgeStrain, Outcome, contact, evaluate, step

Curve = Callable[[float], tuple[float, float]]


@dataclass(frozen=True)
class Flange:
    name: str = "slot"
    t: float = 1.7  # [mm]
    width: float = 28.0  # flange width, wall to free edge [mm]
    length: float = 40.0  # modelled length from the hole's centre along x [mm]
    hole_l: float = 10.0  # opening along x [mm] (equal to hole_w for a round hole)
    hole_w: float = 7.0  # opening along y [mm]
    body_d: float = 6.6
    bulb_d: float = 10.0
    edge_r: float = 1.0
    bulb_h: float = 2.0
    sheet: Metal = AL6063_T6
    mu: float = 0.2
    eps_f: float = 0.30
    travel: float = 5.0
    n_side: int = 8  # O-grid divisions on each short side (the long side has twice as many)
    n_rad: int = 14  # O-grid divisions from the opening outward
    max_inc: float = 0.01
    penalty: float = 1e6
    contact: str = "NODE TO SURFACE"
    clamp_all: bool = False  # clamp every outer edge (a check against the axisymmetric model)


def opening(f: Flange, th: float) -> tuple[float, float]:
    """Point on the opening's edge along the ray at angle th (obround: half-length, half-width)."""
    rho = f.hole_w / 2
    c = max(f.hole_l / 2 - rho, 0.0)
    cs, sn = math.cos(th), math.sin(th)
    if abs(sn) > 1e-12:
        tl = rho / abs(sn)
        if tl * abs(cs) <= c:
            return tl * cs, tl * sn
    tc = c * abs(cs) + math.sqrt(max(c * c * cs * cs - c * c + rho * rho, 0.0))
    return tc * cs, tc * sn


def ogrid(
    m: Mesh2,
    inner: Curve,
    half: float,
    n_side: int,
    rad: list[float],
    elset: str,
) -> None:
    """Rings from a curve inner(th) out to the half-square [0, half] x [-half, half]."""
    sides: list[tuple[Curve, int]] = [
        (lambda s: (s * half, -half), n_side),  # bottom, x from 0 to half
        (lambda s: (half, -half + 2 * s * half), 2 * n_side),  # right, y up
        (lambda s: (half - s * half, half), n_side),  # top, x back to 0
    ]
    for edge, n in sides:

        def f(s: float, u: float, edge: Curve = edge) -> tuple[float, float]:
            ox, oy = edge(s)
            ix, iy = inner(math.atan2(oy, ox))
            return ix + u * (ox - ix), iy + u * (oy - iy)

        m.block(f, graded(n), rad, elset)


def deck(f: Flange, m: Mesh3 | None = None) -> str:
    """The deck; the mesh is built into m when given (for reading results by node)."""
    w2, t = f.width / 2, f.t
    rs, rb = f.body_d / 2, f.bulb_d / 2
    sq = rb + 3.0  # half-size of the O-grid square around the opening
    if not (sq < w2 and f.hole_w / 2 > rs and f.hole_w < f.hole_l + 1e-9):
        raise ValueError("opening must clear the body; slot long axis along x")
    # Flange plan.
    p = Mesh2(order=2)
    ogrid(p, lambda th: opening(f, th), sq, f.n_side, graded(f.n_rad, 8.0), "SHEET")
    ns = 3
    p.block(lambda s, u: (s * sq, -w2 + u * (w2 - sq)), graded(f.n_side), graded(ns), "SHEET")
    p.block(lambda s, u: (s * sq, sq + u * (w2 - sq)), graded(f.n_side), graded(ns), "SHEET")
    nx = 8
    for y0, y1, n in ((-w2, -sq, ns), (-sq, sq, 2 * f.n_side), (sq, w2, ns)):

        def right(s: float, u: float, y0: float = y0, y1: float = y1) -> tuple[float, float]:
            return sq + s * (f.length - sq), y0 + u * (y1 - y0)

        p.block(right, graded(nx, 4.0), graded(n), "SHEET")
    m = m if m is not None else Mesh3()
    m.sweep(p, p.elsets["SHEET"], lambda x, y, w: w * t, graded(2), "SHEET")
    # Bulb plan: core square, ring to the body's radius, ring to the bulb's radius.
    b = Mesh2(order=2)
    a, nc = rs * 0.45, 4
    b.block(lambda s, u: (s * a, -a + 2 * u * a), graded(nc), graded(2 * nc), "CORE")

    def circ_body(th: float) -> tuple[float, float]:
        return rs * math.cos(th), rs * math.sin(th)

    ogrid_out(b, circ_body, a, nc, graded(3), "CORE", None)
    ogrid_out(b, circ_body, rs, nc, graded(max(4, round((rb - rs) / 0.4))), "RING", rb)
    tb = t + GAP
    zt = tb + f.bulb_h
    er = min(f.edge_r, 0.5 * (rb - rs))  # rounding stays clear of the body

    def zbot(x: float, y: float) -> float:
        d = math.hypot(x, y) - (rb - er)
        return tb if d <= 0 else tb + er - math.sqrt(max(er**2 - d * d, 0.0))

    m.sweep(b, b.elsets["CORE"], lambda x, y, w: -2.0 + w * (tb + 2.0), graded(4), "BULB")
    m.sweep(b, b.elsets["CORE"], lambda x, y, w: tb + w * f.bulb_h, graded(2), "BULB")
    m.sweep(b, b.elsets["RING"], lambda x, y, w: zbot(x, y) * (1 - w) + zt * w, graded(2), "BULB")
    tol = 1e-6
    reach = rb + 2.5

    def near(x: float, y: float) -> bool:
        return math.hypot(x, y) < reach

    slave = m.faces_where("SHEET", lambda x, y, z: abs(z - t) < tol and near(x, y))
    slave += m.faces_where("SHEET", lambda x, y, z: on_edge(f, x, y))
    master = m.faces_where(
        "BULB", lambda x, y, z: abs(z - zbot(x, y)) < tol and math.hypot(x, y) > rs - tol
    )
    master += m.faces_where(
        "BULB", lambda x, y, z: abs(math.hypot(x, y) - rs) < tol and z <= tb + tol
    )
    return (
        "*HEADING\nflange pull-through, 3D half model\n"
        + m.deck("C3D20R")
        + nset(
            "WALL",
            m.nodes_where(
                lambda x, y, z: (
                    abs(y + w2) < tol
                    or (f.clamp_all and (abs(y - w2) < tol or abs(x - f.length) < tol))
                )
            ),
        )
        + nset("SYM", m.nodes_where(lambda x, y, z: abs(x) < tol))
        + nset("DRIVE", m.nodes_where(lambda x, y, z: abs(z - zt) < tol))
        + nset("HOLE", hole_nodes(m, f))
        + surface("SSHEET", slave)
        + surface("SBULB", master)
        + f.sheet.card()
        + STEEL.card().split("*PLASTIC")[0]
        + f"*SOLID SECTION,ELSET=SHEET,MATERIAL={f.sheet.name}\n"
        + "*SOLID SECTION,ELSET=BULB,MATERIAL=STEEL\n"
        + contact(f.mu, f.penalty, f.contact)
        + "*BOUNDARY\nWALL,1,3\nSYM,1,1\nDRIVE,2,2\n"
    ) + step(f, "DRIVE", 3)


def ogrid_out(
    m: Mesh2,
    inner: Curve,
    half: float,
    n_side: int,
    rad: list[float],
    elset: str,
    radius: float | None,
) -> None:
    """Rings from the half-square of `half` (radius None) or a circle of `half` out to a circle."""
    sides: list[tuple[Curve, int, float, float]] = [
        (lambda s: (s * half, -half), n_side, -math.pi / 2, -math.pi / 4),
        (lambda s: (half, -half + 2 * s * half), 2 * n_side, -math.pi / 4, math.pi / 4),
        (lambda s: (half - s * half, half), n_side, math.pi / 4, math.pi / 2),
    ]
    for edge, n, th0, th1 in sides:

        def f(
            s: float,
            u: float,
            edge: Curve = edge,
            th0: float = th0,
            th1: float = th1,
        ) -> tuple[float, float]:
            if radius is None:  # from the square (inner) to the circle `inner`
                sx, sy = edge(s)
                th = th0 + s * (th1 - th0)
                ox, oy = inner(th)
                return sx + u * (ox - sx), sy + u * (oy - sy)
            th = th0 + s * (th1 - th0)
            ix, iy = inner(th)
            return ix + u * (radius * math.cos(th) - ix), iy + u * (radius * math.sin(th) - iy)

        m.block(f, graded(n), rad, elset)


def on_edge(f: Flange, x: float, y: float) -> bool:
    ox, oy = opening(f, math.atan2(y, x))
    return math.hypot(x - ox, y - oy) < 1e-6


def hole_nodes(m: Mesh3, f: Flange) -> list[int]:
    """The opening's edge nodes on the flange's two faces."""
    return m.nodes_where(lambda x, y, z: z in (0.0, f.t) and on_edge(f, x, y))


def edge_strain(m: Mesh3, f: Flange) -> EdgeStrain:
    """Largest true stretch of the opening's edge between neighbouring nodes, either face."""
    ids = hole_nodes(m, f)
    rows = [
        sorted(
            (i for i in ids if m.nodes[i - 1][2] == z),
            key=lambda i: math.atan2(m.nodes[i - 1][1], m.nodes[i - 1][0]),
        )
        for z in (0.0, f.t)
    ]

    def g(d: dict[int, tuple[float, float, float]]) -> float:
        worst = 0.0
        for row in rows:
            for a, b in itertools.pairwise(row):
                pa, pb = m.nodes[a - 1], m.nodes[b - 1]
                ua, ub = d[a], d[b]
                l0 = math.dist(pa, pb)
                l1 = math.dist([pa[k] + ua[k] for k in range(3)], [pb[k] + ub[k] for k in range(3)])
                worst = max(worst, math.log(l1 / l0))
        return worst

    return g


def solve(f: Flange) -> Outcome:
    m = Mesh3()
    text = deck(f, m)
    res = ccx.run(text, f.name, allow_partial=True)
    # Half model: the joint's force is twice the reported one.
    return evaluate(f, res, edge_strain(m, f), dof=3, scale=2.0)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--hole", default="10x7", help="LxW of the opening [mm], e.g. 10x7 or 6.8x6.8")
    ap.add_argument("--bulb", type=float, default=10.0)
    ap.add_argument("--travel", type=float, default=5.0)
    a = ap.parse_args()
    hl, hw = (float(v) for v in a.hole.split("x"))
    f = replace(Flange(), name="flange", hole_l=hl, hole_w=hw, bulb_d=a.bulb, travel=a.travel)
    o = solve(f)
    print(
        f"peak {o.peak_n:.0f} N at {o.peak_u_mm:.2f} mm ({o.limit}); max edge strain "
        f"{max(o.edge, default=0):.3f} at {o.u_mm[-1]:.2f} mm; wall {o.wall_s:.0f} s; "
        f"peak RSS {o.rss_mib:.0f} MiB"
    )


if __name__ == "__main__":
    main()
