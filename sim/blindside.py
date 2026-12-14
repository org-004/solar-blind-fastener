"""3D pull-through of blind sides of any star-shaped footprint from the frame flange's 7 x 10 slot.

The flange, slot, contact, material, fracture criterion and peak are those of sim/flange.py; the
blind side here is a rigid-like steel plate whose footprint is star-shaped about the rivet body:
its edge is r = R(theta) from the body's axis. Three families pass the slot:

- `round`: a formed bulb of radius `reach` (a bulbing rivet's blind head);
- `legs`: `n_legs` straight legs of width `arm_w` reaching `reach` from the axis, the first at
  `angle` degrees from the slot's long axis x (split-leg / tri-fold rivets, folding wings);
- `bar`: two legs back to back, a bar of length 2 * `reach` (a toggle or hammerhead that turns).

Between legs a collar of `collar` mm stands outside the body. The bearing may sit `offset` mm off
the slot's centre along x (a full model then replaces the half model about x = 0).

Two loadings, both travel-driven: `cycle_u` empty drives the blind side `travel` mm down (the
peak and fracture onset); `cycle_u` given drives it to each travel in turn and back to none, and
reads the permanent set: the travel at which the force falls to `hold` N on the way back, less
the travel at which it first reached `hold` (force-driven cycles failed to converge at first
contact for the legs and the bars).
Deck units: mm, N, MPa. Run: `.venv/bin/python -m sim.blindside --help`.
"""

from __future__ import annotations

import argparse
import itertools
import math
from collections.abc import Callable
from dataclasses import dataclass, field, replace

from sim import ccx, flange
from sim.materials import AL6063_T5, STEEL, Metal
from sim.mesh import Mesh2, Mesh3, graded, nset, surface
from sim.pullthrough import GAP, Outcome, contact, evaluate

Pt = tuple[float, float]


@dataclass(frozen=True)
class Blind:
    name: str = "bs"
    shape: str = "round"  # round | legs | bar
    reach: float = 6.6  # bulb radius, or a leg's reach from the axis [mm]
    arm_w: float = 5.0  # width of a leg or the bar [mm]
    n_legs: int = 3
    angle: float = 90.0  # direction of the first leg or the bar, degrees from x
    collar: float = 0.5  # radial collar outside the body between legs [mm]
    offset: float = 0.0  # bearing's centre off the slot's centre along x [mm]
    t: float = 1.7
    width: float = 28.0
    length: float = 40.0
    hole_l: float = 10.0
    hole_w: float = 7.0
    body_d: float = 6.6
    edge_r: float = 0.5
    bulb_h: float = 2.0
    sheet: Metal = AL6063_T5
    mu: float = 0.2
    eps_f: float = 0.30
    travel: float = 5.0
    n_side: int = 8  # sheet O-grid divisions on a short side of the half model
    n_rad: int = 14
    n_ang: int = 6  # blind side: divisions per 45 degrees
    max_inc: float = 0.01
    penalty: float = 2e5
    contact: str = "SURFACE TO SURFACE"
    cycle_u: tuple[float, ...] = ()  # travels to unload from [mm]
    unload_by: float = 1.2  # each unloading goes back this far (contact is lost well before) [mm]
    first_inc: float = 0.0  # first increment of a travel run, of the travel (0: max_inc / 2)
    cycle_du: float = 0.1  # largest travel increment of a loading [mm]
    hold: float = 30.0  # force taken as contact lost on the way back [N]
    # The frame wall (run 721). wall_h 0: the flange is clamped along y = -width/2 (run 712).
    # wall_h > 0: a wall wall_t thick stands on the flange's outer wall_t, up to wall_h above the
    # flange's top face, where it is clamped (`wall_top` "clamped") or held on its mid-line only
    # ("pinned": free to rotate).
    wall_h: float = 0.0
    wall_t: float = 1.7
    wall_top: str = "clamped"
    reach_y: float = 0.0  # legs or bar across the frame (+-y) reach this far (0: `reach`) [mm]
    n_far: int = 8  # sheet divisions along x beyond the O-grid, each side
    # Deformable legs (run 721): None keeps the blind side elastic steel driven on its whole top
    # face (rigid-like, run 712); a metal makes the part outside the body (`bulb_h` thick) of it,
    # elastic-plastic, and drives the body's top only, so the legs bend as cantilevers.
    leg_metal: Metal | None = None

    @property
    def full(self) -> bool:
        return abs(self.offset) > 1e-9

    def footprint(self, th: float) -> float:
        """R(theta): the blind side's edge from the body's axis."""
        rs = self.body_d / 2
        if self.shape == "round":
            return self.reach
        n, phis = (2, (0.0, 180.0)) if self.shape == "bar" else (self.n_legs, None)
        dirs = phis if phis is not None else tuple(360.0 * k / n for k in range(n))
        r = rs + self.collar
        for d in dirs:
            a = th - math.radians(self.angle + d)
            c, s = math.cos(a), abs(math.sin(a))
            if c <= 1e-12:
                continue
            across = abs(math.sin(math.radians(self.angle + d))) > 0.999
            reach = self.reach_y if across and self.reach_y > 0 else self.reach
            r = max(r, min(reach / c, self.arm_w / 2 / s if s > 1e-12 else math.inf))
        return r

    def r_max(self) -> float:
        return max(self.footprint(2 * math.pi * k / 720) for k in range(720))

    def extent(self) -> tuple[float, float]:
        """Largest reach from the axis along x (the frame) and along y (across it) [mm]."""
        ths = [2 * math.pi * k / 1440 for k in range(1440)]
        rx = max(self.footprint(t) * abs(math.cos(t)) for t in ths)
        ry = max(self.footprint(t) * abs(math.sin(t)) for t in ths)
        return rx, ry

    def area(self) -> float:
        """Footprint area outside the slot (the bearing area) and in total [mm2], by sampling."""
        return bearing_area(self)[0]


def bearing_area(b: Blind, n: int = 400) -> tuple[float, float]:
    """(area outside the slot, whole footprint area) [mm2], by a grid."""
    rm = b.r_max() + 0.1
    h = 2 * rm / n
    fl = flange.Flange(hole_l=b.hole_l, hole_w=b.hole_w)
    out = tot = 0.0
    for i in range(n):
        for j in range(n):
            x, y = -rm + (i + 0.5) * h, -rm + (j + 0.5) * h
            if math.hypot(x, y) > b.footprint(math.atan2(y, x)):
                continue
            tot += h * h
            xs = x + b.offset
            ox, oy = flange.opening(fl, math.atan2(y, xs))
            if math.hypot(xs, y) > math.hypot(ox, oy):
                out += h * h
    return out, tot


def as_flange(b: Blind) -> flange.Flange:
    return flange.Flange(t=b.t, hole_l=b.hole_l, hole_w=b.hole_w)


def sides(half: float, n: int, full: bool) -> list[tuple[Callable[[float], Pt], int, float, float]]:
    """Edges of the square [-half, half]^2 (or its x >= 0 half), counterclockwise, with angles."""
    q = math.pi / 4
    right = (lambda s: (half, -half + 2 * s * half), 2 * n, -q, q)
    if not full:
        return [
            (lambda s: (s * half, -half), n, -2 * q, -q),
            right,
            (lambda s: (half - s * half, half), n, q, 2 * q),
        ]
    return [
        (lambda s: (-half + 2 * s * half, -half), 2 * n, -3 * q, -q),
        right,
        (lambda s: (half - 2 * s * half, half), 2 * n, q, 3 * q),
        (lambda s: (-half, half - 2 * s * half), 2 * n, 3 * q, 5 * q),
    ]


def rect_sides(hx: float, hy: float, n: int, full: bool) -> list[tuple[Callable[[float], Pt], int]]:
    """Edges of the rectangle [-hx, hx] x [-hy, hy] (or its x >= 0 half), counterclockwise."""
    right = (lambda s: (hx, -hy + 2 * s * hy), 2 * n)
    if not full:
        return [(lambda s: (s * hx, -hy), n), right, (lambda s: (hx - s * hx, hy), n)]
    return [
        (lambda s: (-hx + 2 * s * hx, -hy), 2 * n),
        right,
        (lambda s: (hx - 2 * s * hx, hy), 2 * n),
        (lambda s: (-hx, hy - 2 * s * hy), 2 * n),
    ]


def ogrid(
    m: Mesh2,
    inner: Callable[[float], Pt],
    hx: float,
    hy: float,
    n: int,
    rad: list[float],
    full: bool,
) -> None:
    """Sheet rings from the opening out to the rectangle hx x hy (rays through it)."""
    for edge, k in rect_sides(hx, hy, n, full):

        def f(s: float, u: float, edge: Callable[[float], Pt] = edge) -> Pt:
            ox, oy = edge(s)
            ix, iy = inner(math.atan2(oy, ox))
            return ix + u * (ox - ix), iy + u * (oy - iy)

        m.block(f, graded(k), rad, "SHEET")


def rings(
    m: Mesh2,
    half: float,
    n: int,
    rad: list[float],
    elset: str,
    full: bool,
    inner_r: Callable[[float], float] | None,
    outer_r: Callable[[float], float],
) -> None:
    """Rings at uniform angle from the square of `half` (inner_r None) or a star curve outward."""
    for edge, k, th0, th1 in sides(half, n, full):

        def f(
            s: float,
            u: float,
            edge: Callable[[float], Pt] = edge,
            th0: float = th0,
            th1: float = th1,
        ) -> Pt:
            th = th0 + s * (th1 - th0)
            if inner_r is None:
                ix, iy = edge(s)
            else:
                ri = inner_r(th)
                ix, iy = ri * math.cos(th), ri * math.sin(th)
            ro = outer_r(th)
            return ix + u * (ro * math.cos(th) - ix), iy + u * (ro * math.sin(th) - iy)

        m.block(f, graded(k), rad, elset)


@dataclass
class Built:
    mesh: Mesh3 = field(default_factory=Mesh3)
    deck: str = ""


def deck(b: Blind) -> Built:
    out = Built()
    m = out.mesh
    w2, t, full, x0 = b.width / 2, b.t, b.full, b.offset
    rs = b.body_d / 2
    rmax = b.r_max()
    rx, ry = b.extent()
    yw = -w2 + b.wall_t  # the wall's inner face (the flange's outer wall_t is under the wall)
    sqy = min(rmax + abs(x0) + 3.0, -yw - 0.5)
    sqx = max(rx + abs(x0) + 3.0, sqy)  # a square (as run 712) unless the footprint is long in x
    fl = as_flange(b)
    if not (ry < sqy and sqx < b.length and b.hole_w / 2 > rs and abs(x0) + rs < b.hole_l / 2):
        raise ValueError("blind side too large for the flange model, or body off the slot")
    # Flange plan, slot at the origin.
    p = Mesh2(order=2)
    ogrid(p, lambda th: flange.opening(fl, th), sqx, sqy, b.n_side, graded(b.n_rad, 8.0), full)
    ns = 3
    xa = -sqx if full else 0.0
    nxs = 2 * b.n_side if full else b.n_side
    lower = ((-w2, yw, 2), (yw, -sqy, ns)) if b.wall_h > 0 else ((-w2, -sqy, ns),)
    rows = (*lower, (-sqy, sqy, 2 * b.n_side), (sqy, w2, ns))
    for y0, y1, n in rows:  # beside the O-grid (as run 712: these first, then the far blocks)
        if n == 2 * b.n_side:
            continue

        def mid(s: float, u: float, y0: float = y0, y1: float = y1) -> Pt:
            return xa + s * (sqx - xa), y0 + u * (y1 - y0)

        p.block(mid, graded(nxs), graded(n), "SHEET")
    for y0, y1, n in rows:
        for sgn in (1, -1) if full else (1,):

            def far(s: float, u: float, y0: float = y0, y1: float = y1, sg: int = sgn) -> Pt:
                return sg * (sqx + s * (b.length - sqx)), y0 + u * (y1 - y0)

            p.block(far, graded(b.n_far, 4.0), graded(n), "SHEET")
    m.sweep(p, p.elsets["SHEET"], lambda x, y, w: w * t, graded(2), "SHEET")
    if b.wall_h > 0:  # the frame wall on the flange's outer strip, up to wall_h above its top

        def centre_y(e: int) -> float:
            return sum(p.nodes[i - 1][1] for i in p.elems[e - 1][:4]) / 4

        under = [e for e in p.elsets["SHEET"] if centre_y(e) < yw]
        nz = max(4, round(b.wall_h / 3.0))
        m.sweep(p, under, lambda x, y, w: t + w * b.wall_h, graded(nz), "SHEET")
    # Blind side plan about its own axis, then shifted by the offset.
    q = Mesh2(order=2)
    a, nc = rs * 0.45, b.n_ang
    if full:
        q.block(lambda s, u: (-a + 2 * s * a, -a + 2 * u * a), graded(2 * nc), graded(2 * nc), "C")
    else:
        q.block(lambda s, u: (s * a, -a + 2 * u * a), graded(nc), graded(2 * nc), "C")
    rings(q, a, nc, graded(3), "C", full, None, lambda th: rs)
    nr = max(4, round((rmax - rs) / 0.5))
    rings(q, a, nc, graded(nr, 0.5), "R", full, lambda th: rs, b.footprint)
    tb = t + GAP
    zt = tb + b.bulb_h

    def zbot(x: float, y: float) -> float:
        th = math.atan2(y, x)
        rr = b.footprint(th)
        er = min(b.edge_r, 0.5 * (rr - rs))
        d = math.hypot(x, y) - (rr - er)
        return tb if d <= 0 else tb + er - math.sqrt(max(er**2 - d * d, 0.0))

    core, ring = q.elsets["C"], q.elsets["R"]
    q.nodes = [(x + x0, y) for x, y in q.nodes]  # the blind side's axis at x0

    def zb(x: float, y: float) -> float:
        return zbot(x - x0, y)

    m.sweep(q, core, lambda x, y, w: -2.0 + w * (tb + 2.0), graded(4), "BULB")
    m.sweep(q, core, lambda x, y, w: tb + w * b.bulb_h, graded(2), "BULB")
    legs = "LEG" if b.leg_metal is not None else "BULB"
    m.sweep(q, ring, lambda x, y, w: zb(x, y) * (1 - w) + zt * w, graded(2), legs)
    tol = 1e-6
    reach = rmax + 2.5

    def near(x: float, y: float) -> bool:
        return math.hypot(x - x0, y) < reach and y > yw + tol

    slave = m.faces_where("SHEET", lambda x, y, z: abs(z - t) < tol and near(x, y))
    slave += m.faces_where("SHEET", lambda x, y, z: flange.on_edge(fl, x, y))
    master = m.faces_where(
        legs,
        lambda x, y, z: abs(z - zb(x, y)) < tol and math.hypot(x - x0, y) > rs - tol,
    )
    master += m.faces_where(
        "BULB", lambda x, y, z: abs(math.hypot(x - x0, y) - rs) < tol and z <= tb + tol
    )
    top = m.nodes_where(lambda x, y, z: abs(z - zt) < tol)
    if b.leg_metal is not None:  # drive the body only
        top = [i for i in top if math.hypot(m.nodes[i - 1][0] - x0, m.nodes[i - 1][1]) < rs + tol]
    drive = min(top, key=lambda i: math.hypot(m.nodes[i - 1][0] - x0, m.nodes[i - 1][1]))
    text = (
        "*HEADING\nblind-side pull-through, 3D\n"
        + m.deck("C3D20R")
        + nset("WALL", wall_nodes(b, m))
        + (nset("SYM", m.nodes_where(lambda x, y, z: abs(x) < tol)) if not full else "")
        + nset("TOP", top)
        + nset("DRIVE", [drive])
        + nset("HOLE", flange.hole_nodes(m, fl))
        + surface("SSHEET", slave)
        + surface("SBULB", master)
        + b.sheet.card()
        + STEEL.card().split("*PLASTIC")[0]
        + f"*SOLID SECTION,ELSET=SHEET,MATERIAL={b.sheet.name}\n"
        + "*SOLID SECTION,ELSET=BULB,MATERIAL=STEEL\n"
        + (
            b.leg_metal.card() + f"*SOLID SECTION,ELSET=LEG,MATERIAL={b.leg_metal.name}\n"
            if b.leg_metal is not None
            else ""
        )
        + contact(b.mu, b.penalty, b.contact)
        + "*BOUNDARY\nWALL,1,3\nTOP,1,2\n"
        + ("SYM,1,1\n" if not full else "")
    )
    out.deck = text + steps(b)
    return out


def wall_nodes(b: Blind, m: Mesh3) -> list[int]:
    """The held nodes: the flange's outer edge, or the wall's top (all of it, or its mid-line)."""
    w2, tol = b.width / 2, 1e-6
    if b.wall_h <= 0:
        return m.nodes_where(lambda x, y, z: abs(y + w2) < tol)
    ztop = b.t + b.wall_h
    top = m.nodes_where(lambda x, y, z: abs(z - ztop) < tol)
    if b.wall_top == "clamped":
        return top
    if b.wall_top != "pinned":
        raise ValueError(f"wall_top {b.wall_top}")
    mid = -w2 + b.wall_t / 2
    return [i for i in top if abs(m.nodes[i - 1][1] - mid) < tol]


def steps(b: Blind) -> str:
    """Travel to `travel`, or to each of `cycle_u` and back to none."""
    pr = "*NODE PRINT,NSET=TOP,TOTALS=ONLY\nRF\n*NODE PRINT,NSET=HOLE\nU\n"
    if not b.cycle_u:
        return (
            "*STEP,NLGEOM,INC=10000\n*STATIC\n"
            f"{b.first_inc or b.max_inc / 2},1.0,1e-7,{b.max_inc}\n"
            f"*BOUNDARY\nTOP,3,3,{-b.travel}\n" + pr + "*END STEP\n"
        )
    s = ""
    pos = 0.0
    for u, back in zip(b.cycle_u, backs(b), strict=True):
        du = b.cycle_du
        s += (
            f"*STEP,NLGEOM,INC=10000\n*STATIC\n{du / 2:.4g},{u - pos:.6g},1e-7,{du:.4g}\n"
            f"*BOUNDARY\nTOP,3,3,{-u}\n" + pr + "*END STEP\n"
        )
        s += (
            f"*STEP,NLGEOM,INC=10000\n*STATIC\n0.05,{u - back:.6g},1e-7,0.1\n"
            f"*BOUNDARY\nTOP,3,3,{-back}\n" + pr + "*END STEP\n"
        )
        pos = back
    return s


def backs(b: Blind) -> list[float]:
    """Travel each cycle returns to: `unload_by` short of its top (or none)."""
    return [max(0.0, u - b.unload_by) for u in b.cycle_u]


def scale(b: Blind) -> float:
    return 1.0 if b.full else 2.0


def solve(b: Blind) -> Outcome:
    """Travel-driven run: force-travel curve, peak and its limit (as sim/flange.py)."""
    bt = deck(b)
    res = ccx.run(bt.deck, b.name, allow_partial=True)
    res.totals["DRIVE"] = res.totals.get("TOP", [])
    return evaluate(b, res, flange.edge_strain(bt.mesh, as_flange(b)), dof=3, scale=scale(b))


@dataclass
class Cycles:
    """Per cycle: the force reached at the travel, and the permanent set after it."""

    case: Blind
    u_max: list[float] = field(default_factory=list)  # travels reached [mm]
    f_max: list[float] = field(default_factory=list)  # force at that travel [N]
    set_mm: list[float] = field(default_factory=list)
    edge_max: list[float] = field(default_factory=list)
    u_hold_first: float = 0.0
    curve_t: list[float] = field(default_factory=list)
    curve_u: list[float] = field(default_factory=list)
    curve_f: list[float] = field(default_factory=list)
    curve_edge: list[float] = field(default_factory=list)
    complete: bool = True
    wall_s: float = 0.0
    rss_mib: float = 0.0


def cycles(b: Blind) -> Cycles:
    """Travel cycles: force at each travel and the permanent set on the way back."""
    bt = deck(b)
    res = ccx.run(bt.deck, b.name, allow_partial=True)
    strain = flange.edge_strain(bt.mesh, as_flange(b))
    out = Cycles(case=b, complete=res.complete, wall_s=res.wall_s, rss_mib=res.peak_rss_mib)
    edges = {tm: strain(d) for tm, d in res.disp.get("HOLE", [])}
    # Each step's time is the travel it covers, so the total time is the path's length.
    ends: list[tuple[float, float, int]] = []  # (time, travel, +1 loading / -1 unloading)
    pos, t = 0.0, 0.0
    for uk, back in zip(b.cycle_u, backs(b), strict=True):
        t += uk - pos
        ends.append((t, uk, +1))
        t += uk - back
        ends.append((t, back, -1))
        pos = back
    for tm, tot in res.totals.get("TOP", []):
        u = 0.0
        for te, ue, sg in ends:
            if tm <= te + 1e-9:
                u = ue - sg * (te - tm)
                break
        out.curve_t.append(tm)
        out.curve_u.append(u)
        out.curve_f.append(-tot[2] * scale(b))
        out.curve_edge.append(edges.get(tm, 0.0))
    pts = list(zip(out.curve_t, out.curve_u, out.curve_f, out.curve_edge, strict=True))
    first = [(f, u) for t, u, f, _ in pts if t <= ends[0][0] + 1e-9]
    out.u_hold_first = cross(b.hold, [(0.0, 0.0), *first])
    for k, uk in enumerate(b.cycle_u):
        t_top, t_back = ends[2 * k][0], ends[2 * k + 1][0]
        top = [p for p in pts if abs(p[0] - t_top) < 1e-6]
        bk = [(f, u) for t, u, f, _ in pts if t_top - 1e-9 <= t <= t_back + 1e-9]
        if not top:
            break
        out.u_max.append(uk)
        out.f_max.append(top[0][2])
        out.edge_max.append(top[0][3])
        if bk and bk[-1][0] <= b.hold:
            out.set_mm.append(cross(b.hold, bk) - out.u_hold_first)
    return out


def cross(level: float, pts: list[tuple[float, float]]) -> float:
    """Travel at which the force (first item) first crosses `level` along pts."""
    for (f0, u0), (f1, u1) in itertools.pairwise(pts):
        if (f0 - level) * (f1 - level) <= 0 and f1 != f0:
            return u0 + (level - f0) / (f1 - f0) * (u1 - u0)
    return pts[-1][1]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--shape", default="round", choices=["round", "legs", "bar"])
    ap.add_argument("--reach", type=float, default=6.6)
    ap.add_argument("--arm-w", type=float, default=5.0)
    ap.add_argument("--legs", type=int, default=3)
    ap.add_argument("--angle", type=float, default=90.0)
    ap.add_argument("--offset", type=float, default=0.0)
    ap.add_argument("--t", type=float, default=1.7)
    ap.add_argument("--travel", type=float, default=5.0)
    ap.add_argument("--cycles", default="", help="travels to unload from [mm], e.g. 1,2")
    ap.add_argument("--deck", action="store_true", help="print the deck only")
    a = ap.parse_args()
    b = replace(
        Blind(),
        shape=a.shape,
        reach=a.reach,
        arm_w=a.arm_w,
        n_legs=a.legs,
        angle=a.angle,
        offset=a.offset,
        t=a.t,
        travel=a.travel,
        cycle_u=tuple(float(v) for v in a.cycles.split(",") if v),
    )
    if a.deck:
        print(deck(b).deck)
        return
    if b.cycle_u:
        c = cycles(b)
        for u, f, st in zip(c.u_max, c.f_max, c.set_mm, strict=False):
            print(f"travel {u:.3f} mm: force {f:.0f} N, permanent set {st:.3f} mm")
        print(f"complete {c.complete}; wall {c.wall_s:.0f} s")
        return
    o = solve(b)
    print(
        f"peak {o.peak_n:.0f} N at {o.peak_u_mm:.2f} mm ({o.limit}); max edge strain "
        f"{max(o.edge, default=0):.3f}; wall {o.wall_s:.0f} s; peak RSS {o.rss_mib:.0f} MiB"
    )


if __name__ == "__main__":
    main()
