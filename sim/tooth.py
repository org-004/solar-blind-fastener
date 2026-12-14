"""A tooth (cone, ridge or ball) pressed into anodised aluminium: force, oxide cracking, bare metal.

Axisymmetric (CAX8R) for a cone or a ball, plane strain (CPE8R, per mm of ridge) for a ridge. The
substrate is an elastic-plastic aluminium plate resting on a rigid support; on it a bonded brittle
anodic layer (elastic, perfectly plastic at H/3 in compression); the tooth is elastic-plastic steel
driven down by its top face. Contact tooth-on-layer is penalty surface-to-surface with Coulomb
friction. Per increment the model reports: force against depth; the layer's maximum principal
strain, from which the depth at which it first cracks through its whole thickness is found (a column
of layer elements all past the cracking strain); the contact geometry, from which the bare-metal
flank area follows (the tooth's contact flank deeper than one layer thickness below the contact
edge, once the layer is cracked through: the fragments are taken to stay in that band, ours).
Deck units: mm, N, MPa. Run: `.venv/bin/python -m sim.tooth --help`.
"""

from __future__ import annotations

import argparse
import itertools
import math
import os
import re
import resource
import subprocess
import tempfile
import time
from dataclasses import dataclass, field, replace
from pathlib import Path

from sim import ccx
from sim.materials import AL6063_T5, Metal
from sim.mesh import Map2, Mesh2, graded, id_lines, nset, surface

GAP = 2e-4  # initial gap tooth to surface [mm]


@dataclass(frozen=True)
class Oxide:
    """Anodic layer: elastic, perfectly plastic at hardness / 3 (Tabor); cracks in tension."""

    name: str = "OXIDE"
    e: float = 28_000.0  # [MPa] sulfuric film in tension: Shimpo et al. 2003 (published)
    nu: float = 0.25  # ours
    hardness: float = 4_000.0  # [MPa] criterion.py's 4 GPa; Sey et al. 2026 give 3-5 GPa intact
    eps_c: float = 0.005  # cracking strain: 140 MPa / 28 GPa (Shimpo: strength 140-220 MPa)

    def card(self) -> str:
        return (
            f"*MATERIAL,NAME={self.name}\n*ELASTIC\n{self.e},{self.nu}\n"
            f"*PLASTIC\n{self.hardness / 3:.6g},0\n"
        )


@dataclass(frozen=True)
class Elastic:
    """An elastic indenter (rigid-like diamond stand-in, or a WC ball)."""

    name: str
    e: float
    nu: float

    def card(self) -> str:
        return f"*MATERIAL,NAME={self.name}\n*ELASTIC\n{self.e},{self.nu}\n"


# Tooth metals at fastener-standard minima (published); uniform strain ours.
STAINLESS = Metal("SSA270", 193_000, 0.29, 450, 700, 0.15, "ISO 3506-1 A2-70 min; eu ours")
CARBON = Metal("CS88", 205_000, 0.29, 640, 800, 0.06, "ISO 898-1 class 8.8 min; eu ours")
# Substrate of the published sphere test (Sey et al. 2026): 6061-T6 at EN 755-2 minimum.
AL6061_T6 = Metal("AL6061T6", 69_000, 0.33, 240, 260, 0.06, "EN 755-2 min (T6); eu ours")
RIGID = Elastic("RIGID", 2.0e6, 0.2)  # ten times steel: a rigid indenter for the Meyer check
WC = Elastic("WC", 600_000.0, 0.22)  # WC-6Co ball (handbook, ours)


@dataclass(frozen=True)
class Case:
    name: str = "cone70"
    shape: str = "cone"  # "cone", "ridge" (plane strain) or "ball"
    half_angle: float = 70.3  # [deg] from the axis / symmetry plane; 70.3 = Vickers' area
    tip_r: float = 0.005  # tip rounding radius [mm] (ours), or the ball's radius
    tooth: Metal | Elastic = RIGID
    oxide: Oxide | None = field(default_factory=Oxide)
    ox_t: float = 0.025  # layer thickness [mm]
    sub: Metal = AL6063_T5
    sub_t: float = 1.7  # plate thickness [mm] (the frame flange)
    width: float = 1.5  # model radius / half width [mm]
    fine: float = 0.3  # extent of the uniform fine zone [mm]
    h: float = 0.004  # element size in the fine zone [mm]
    n_ox: int = 4  # elements through the layer
    tooth_w: float = 0.3  # tooth model radius / half width [mm]
    tooth_h: float = 0.2  # tooth height above its edge [mm]
    mu: float = 0.15  # friction, tooth on layer (ours)
    penalty: float = 1e7  # [MPa/mm]
    contact: str = "SURFACE TO SURFACE"
    travel: float = 0.08  # tooth travel [mm]
    max_inc: float = 0.01
    unload: bool = False  # second step back to the start (residual impression)
    tooth_full: bool = True  # full-integration tooth elements (a yielding tip hourglasses in CAX8R)
    tooth_grade: float = 10.0  # tooth mesh: outer element / element at the tip


@dataclass
class Outcome:
    case: Case
    travel_mm: list[float] = field(default_factory=list)  # drive travel of the tooth's top
    depth_mm: list[float] = field(default_factory=list)  # tip below the original surface
    f_n: list[float] = field(default_factory=list)  # a tooth (cone, ball) or a mm of ridge
    contact_r_mm: list[float] = field(default_factory=list)  # contact edge radius / half width
    bare_mm2: list[float] = field(default_factory=list)  # bare-metal flank area (per mm: ridge)
    cracked: list[bool] = field(default_factory=list)  # layer cracked through somewhere
    crack_depth_mm: float = math.nan
    crack_f_n: float = math.nan
    crack_r_mm: float = math.nan
    residual_depth_mm: float = math.nan  # after unloading: deepest point of the surface
    residual_d_mm: float = math.nan  # after unloading: diameter where the surface crosses z = 0
    wall_s: float = 0.0
    rss_mib: float = 0.0
    complete: bool = True


def profile(c: Case, r: float) -> float:
    """Height of the tooth's underside above its tip at distance r from the axis."""
    if c.shape == "ball":
        rr = min(r, c.tip_r * 0.999)
        return c.tip_r - math.sqrt(c.tip_r**2 - rr**2)
    th = math.radians(c.half_angle)
    rt = c.tip_r * math.cos(th)  # tangent point of the tip round and the flank
    if r <= rt:
        return c.tip_r - math.sqrt(c.tip_r**2 - r**2)
    z_t = c.tip_r - math.sqrt(c.tip_r**2 - rt**2)
    return z_t + (r - rt) / math.tan(th)


def _two_zone(fine: float, total: float, h: float) -> tuple[list[float], list[float]]:
    """Coordinates 0..fine at size h, then graded out to total; returned as two parameter lists."""
    n1 = max(2, round(fine / h))
    n2 = max(4, round(math.log(max((total - fine) / h, 2.0)) * 4))
    return graded(n1), graded(n2, ratio=min(60.0, (total - fine) / h / n2 * 3))


def _rect(r0: float, r1: float, z0: float, z1: float) -> Map2:
    """Maps the unit square onto [r0, r1] x [z0 -> z1]."""

    def f(s: float, u: float) -> tuple[float, float]:
        return r0 + s * (r1 - r0), z0 + u * (z1 - z0)

    return f


@dataclass
class Model:
    deck: str
    ox_cols: list[list[int]]  # layer elements by column (radius), bottom to top
    centres: dict[int, float]  # element id -> radius of its centre
    surf_nodes: list[int]  # layer top nodes (slave side) in the fine zone
    tooth_nodes: list[int]  # tooth underside nodes
    coords: dict[int, tuple[float, float]]


def build(c: Case) -> Model:
    m = Mesh2(order=2)
    s1, s2 = _two_zone(c.fine, c.width, c.h)
    ox_t = c.ox_t  # the band is kept, as metal, when uncoated
    dz_fine = c.fine
    zs1, zs2 = _two_zone(dz_fine, c.sub_t - ox_t, c.h)
    ox_cols: list[list[int]] = []
    for sp, (r0, r1) in ((s1, (0.0, c.fine)), (s2, (c.fine, c.width))):
        # layer: z from -ox_t to 0
        g = m.block(_rect(r0, r1, -ox_t, 0.0), sp, graded(c.n_ox), "OXIDE")
        ox_cols += g
        for zp, (za, zb) in ((zs1, (ox_t, ox_t + dz_fine)), (zs2, (ox_t + dz_fine, c.sub_t))):
            m.block(_rect(r0, r1, -za, -zb), sp, zp, "SUB")
    # Tooth: underside follows the profile, tip at GAP above the surface.
    nt = max(8, round(c.tooth_w / c.h))
    top = GAP + profile(c, c.tooth_w) + c.tooth_h
    tooth = m.block(
        lambda s, u: (
            s * c.tooth_w,
            (GAP + profile(c, s * c.tooth_w)) * (1 - u) + top * u,
        ),
        graded(nt, c.tooth_grade),
        graded(12, 8.0),
        "TOOTH",
    )
    tol = 1e-9
    slave = [(col[-1], 3) for col in ox_cols[: len(s1) - 1]]
    master = [(col[0], 1) for col in tooth]
    two_d = c.shape == "ridge"
    etype = "CPE8R" if two_d else "CAX8R"
    sub_mat = c.sub.name
    ox_mat = c.oxide.name if c.oxide is not None else sub_mat
    tooth_card = c.tooth.card()
    deck = (
        f"*HEADING\ntooth {c.name}\n"
        + (_mesh_cards(m, etype) if c.tooth_full else m.deck(etype))
        + nset("AXIS", m.nodes_where(lambda r, z: abs(r) < tol))
        + nset("BOTTOM", m.nodes_where(lambda r, z: abs(z + c.sub_t) < tol))
        + nset("DRIVE", m.nodes_where(lambda r, z: abs(z - top) < tol))
        + nset("TIP", m.nodes_where(lambda r, z: abs(r) < tol and abs(z - GAP) < tol))
        + surface("SOX", slave)
        + surface("STOOTH", master)
        + c.sub.card()
        + (c.oxide.card() if c.oxide is not None else "")
        + tooth_card
        + (f"*SOLID SECTION,ELSET=SUB,MATERIAL={sub_mat}\n" + ("1.\n" if two_d else ""))
        + (f"*SOLID SECTION,ELSET=OXIDE,MATERIAL={ox_mat}\n" + ("1.\n" if two_d else ""))
        + (f"*SOLID SECTION,ELSET=TOOTH,MATERIAL={c.tooth.name}\n" + ("1.\n" if two_d else ""))
        + f"*CONTACT PAIR,INTERACTION=SI,TYPE={c.contact}\nSOX,STOOTH\n"
        + "*SURFACE INTERACTION,NAME=SI\n*SURFACE BEHAVIOR,PRESSURE-OVERCLOSURE=LINEAR\n"
        + f"{c.penalty:g}\n"
        + (f"*FRICTION\n{c.mu},{c.penalty / 50:g}\n" if c.mu > 0 else "")
        + "*BOUNDARY\nAXIS,1,1\nBOTTOM,2,2\nDRIVE,1,1\n"
    )
    surf_nodes = sorted({n for e, _ in slave for n in _face_nodes(m, e, 3)})
    tooth_nodes = sorted({n for e, _ in master for n in _face_nodes(m, e, 1)})
    deck += _step(c, -c.travel, surf_nodes, tooth_nodes)
    if c.unload:
        deck += _step(c, 0.0, surf_nodes, tooth_nodes)
    centres = {
        e: sum(m.nodes[n - 1][0] for n in m.elems[e - 1][:4]) / 4 for col in ox_cols for e in col
    }
    coords = {n: m.nodes[n - 1] for n in surf_nodes + tooth_nodes}
    return Model(deck, ox_cols, centres, surf_nodes, tooth_nodes, coords)


def _mesh_cards(m: Mesh2, etype: str) -> str:
    """Nodes and elements; the tooth gets full integration (CAX8 / CPE8): its sharp tip yields
    and the reduced-integration element hourglasses there."""
    out = ["*NODE"] + [f"{i + 1},{x:.9g},{y:.9g}" for i, (x, y) in enumerate(m.nodes)]
    tooth = set(m.elsets["TOOTH"])
    for typ, keep in ((etype, False), (etype.rstrip("R"), True)):
        out.append(f"*ELEMENT,TYPE={typ},ELSET=EALL")
        out += [
            f"{i + 1}," + ",".join(map(str, e))
            for i, e in enumerate(m.elems)
            if ((i + 1) in tooth) == keep
        ]
    for name, ids in m.elsets.items():
        out.append(f"*ELSET,ELSET={name}")
        out += id_lines(ids)
    return "\n".join(out) + "\n"


def _face_nodes(m: Mesh2, e: int, face: int) -> list[int]:
    el = m.elems[e - 1]
    a, b = face - 1, face % 4
    return [el[a], el[b], el[4 + a]]


def _step(c: Case, target: float, surf: list[int], tooth: list[int]) -> str:
    out = "*STEP,NLGEOM,INC=10000\n*STATIC\n"
    out += f"{c.max_inc / 4},1.0,1e-8,{c.max_inc}\n"
    out += f"*BOUNDARY\nDRIVE,2,2,{target}\n"
    out += "*NODE PRINT,NSET=DRIVE,TOTALS=ONLY\nRF\n"
    out += "*NSET,NSET=PSURF\n" + "\n".join(id_lines(surf + tooth)) + "\n"
    out += "*NODE PRINT,NSET=PSURF\nU\n"
    if c.oxide is not None:
        out += "*EL PRINT,ELSET=OXIDE\nE\n"
    return out + "*END STEP\n"


_HEAD = re.compile(r"^\s*(\w[\w ]*?) \(.*\) for set (\S+) and time\s+(\S+)")


def parse(text: str) -> list[tuple[float, dict[str, list[list[float]]]]]:
    """Blocks of the .dat by (time, {set kind: rows}); times repeat once per output request."""
    out: list[tuple[float, dict[str, list[list[float]]]]] = []
    cur: list[list[float]] | None = None
    for line in text.splitlines():
        mh = _HEAD.match(line)
        if mh:
            kind = mh.group(1).strip().split()[-1] + ":" + mh.group(2).upper()
            t = float(mh.group(3))
            if not out or out[-1][0] != t or kind in out[-1][1]:
                out.append((t, {}))
            cur = out[-1][1].setdefault(kind, [])
            continue
        if cur is None:
            continue
        parts = line.split()
        if not parts:
            continue
        try:
            cur.append([float(x) for x in parts])
        except ValueError:
            cur = None
    return out


def principal(ex: float, ey: float, ez: float, exy: float) -> float:
    """Largest principal strain: in-plane (r, z) pair and the out-of-plane (hoop) component."""
    c, d = (ex + ey) / 2, math.hypot((ex - ey) / 2, exy)
    return max(c + d, ez)


def evaluate(c: Case, mdl: Model, res_text: str) -> Outcome:
    out = Outcome(case=c)
    scale = 1.0 if c.shape == "ridge" else ccx.AXI_FACTOR
    blocks = parse(res_text)
    step2 = False
    last_t = -1.0
    for t, b in blocks:
        if t < last_t:
            step2 = True
        last_t = t
        rf = b.get("force:DRIVE")
        disp = b.get("displacements:PSURF")
        if rf is None or disp is None:
            continue
        u = {int(r[0]): (r[1], r[2]) for r in disp}
        pos = {n: (mdl.coords[n][0] + u[n][0], mdl.coords[n][1] + u[n][1]) for n in u}
        tooth = sorted(pos[n] for n in mdl.tooth_nodes)
        tip_z = min(z for _, z in tooth)
        depth = -tip_z
        if step2:
            if t >= 0.999:
                surf = sorted(pos[n] for n in mdl.surf_nodes)
                out.residual_depth_mm = -min(z for _, z in surf)
                inner = [r for r, z in surf if z < 0]
                out.residual_d_mm = 2 * max(inner) if inner else 0.0
            continue
        out.travel_mm.append(t * c.travel)
        out.depth_mm.append(depth)
        out.f_n.append(-rf[0][1] * scale)
        # contact: a layer node within 0.1 um of (or into) the tooth underside
        rc, zc = 0.0, 0.0
        for n in mdl.surf_nodes:
            r, z = pos[n]
            zt = _interp(tooth, r)
            if zt is not None and z >= zt - 1e-4 and r > rc:
                rc, zc = r, z
        out.contact_r_mm.append(rc)
        strains = b.get("strains:OXIDE")
        cracked_r = _crack(mdl, strains, c.oxide.eps_c) if strains and c.oxide else None
        out.cracked.append(cracked_r is not None)
        if cracked_r is not None and math.isnan(out.crack_depth_mm):
            out.crack_depth_mm, out.crack_f_n, out.crack_r_mm = depth, out.f_n[-1], cracked_r
        through = c.oxide is None or not math.isnan(out.crack_depth_mm)
        band = zc - c.ox_t if c.oxide is not None else zc
        out.bare_mm2.append(_flank_area(c, tooth, band, rc) if through else 0.0)
    return out


def _interp(poly: list[tuple[float, float]], r: float) -> float | None:
    for (r0, z0), (r1, z1) in itertools.pairwise(poly):
        if r0 <= r <= r1:
            return z0 if r1 == r0 else z0 + (z1 - z0) * (r - r0) / (r1 - r0)
    return None


def _flank_area(c: Case, poly: list[tuple[float, float]], z_band: float, r_max: float) -> float:
    """Tooth surface below z_band and inside the contact radius: area of revolution (cone, ball)
    or two flanks' length per mm (ridge)."""
    a = 0.0
    for (r0, z0), (r1, z1) in itertools.pairwise(poly):
        if r0 >= r_max:
            break
        if z0 >= z_band and z1 >= z_band:
            continue
        w = 1.0
        if z1 > z_band > z0:
            w = (z_band - z0) / (z1 - z0)
        elif z0 > z_band > z1:
            w = (z_band - z1) / (z0 - z1)
        seg = math.hypot(r1 - r0, z1 - z0) * w
        a += 2.0 * seg if c.shape == "ridge" else 2 * math.pi * (r0 + r1) / 2 * seg
    return a


def _crack(mdl: Model, rows: list[list[float]], eps_c: float) -> float | None:
    """Radius of the first column of layer elements that are all past eps_c (IP mean), or None."""
    per: dict[int, list[float]] = {}
    for r in rows:
        per.setdefault(int(r[0]), []).append(principal(r[2], r[3], r[4], r[5]))
    for col in mdl.ox_cols:
        if all(e in per and sum(per[e]) / len(per[e]) >= eps_c for e in col):
            return mdl.centres[col[0]]
    return None


def solve(c: Case) -> Outcome:
    """Runs the case (ccx.run's solver call; the .dat is read here, it carries strain blocks)."""
    mdl = build(c)
    exe = ccx.ccx_path()
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        (work / f"{c.name}.inp").write_text(mdl.deck)
        env = dict(os.environ, OMP_NUM_THREADS="1", CCX_NPROC_EQUATION_SOLVER="1")
        t0 = time.monotonic()
        proc = subprocess.run(
            [str(exe), c.name], cwd=work, env=env, capture_output=True, text=True, check=False
        )
        wall = time.monotonic() - t0
        dat = work / f"{c.name}.dat"
        if not dat.exists():
            raise RuntimeError(f"ccx failed on {c.name}: {proc.stdout[-2000:]}")
        out = evaluate(c, mdl, dat.read_text())
    out.complete = proc.returncode == 0 and "Job finished" in proc.stdout + proc.stderr
    out.wall_s = wall
    out.rss_mib = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 1024.0
    return out


def at_depth(o: Outcome, d: float, key: str = "f_n") -> float:
    """Linear interpolation of a per-increment series at tip depth d (nan if not reached)."""
    ys: list[float] = getattr(o, key)
    for (d0, y0), (d1, y1) in zip(
        zip(o.depth_mm, ys, strict=True), zip(o.depth_mm[1:], ys[1:], strict=True), strict=False
    ):
        if d0 <= d <= d1 and d1 > d0:
            return y0 + (y1 - y0) * (d - d0) / (d1 - d0)
    return math.nan


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--shape", default="cone", choices=["cone", "ridge", "ball"])
    ap.add_argument("--angle", type=float, default=70.3)
    ap.add_argument("--ox", type=float, default=0.025, help="layer thickness mm; 0 for none")
    ap.add_argument("--travel", type=float, default=0.08)
    a = ap.parse_args()
    c = replace(
        Case(),
        shape=a.shape,
        half_angle=a.angle,
        ox_t=a.ox if a.ox > 0 else 0.025,
        oxide=Oxide() if a.ox > 0 else None,
        travel=a.travel,
    )
    o = solve(c)
    for d, f, rc, ab, k in zip(
        o.depth_mm, o.f_n, o.contact_r_mm, o.bare_mm2, o.cracked, strict=True
    ):
        print(f"{d * 1e3:7.2f} um {f:9.2f} N  a {rc * 1e3:7.2f} um  bare {ab * 1e6:9.1f} um2  {k}")
    print(
        f"crack through at {o.crack_depth_mm * 1e3:.1f} um, {o.crack_f_n:.1f} N; {o.wall_s:.0f} s"
    )


if __name__ == "__main__":
    main()
