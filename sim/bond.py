"""Bond of n teeth through anodising, from the simulated tooth cases (sim/results/tooth_*.json).

Per tooth: Holm constriction R = (rho_Al + rho_tooth) / (4 a) with a the radius of a circle of the
simulated bare-metal flank area (the convention of research/bonding/criterion.py); n teeth in
parallel plus Greenwood's cluster term for teeth spread over the head's bearing ring. Checks: the
same formula on the closed-form Vickers flank (criterion.py) and the WEEB figures there. Then the
fewest teeth and the force a face for <= 1 mohm with the layer cracked through at every tooth, and
the margin a 1/4 in blind rivet's setting force gives over that force.
Run: `.venv/bin/python -m sim.bond` (reads the results; no solver).
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

from research.bonding import criterion as cr

RESULTS = Path(__file__).resolve().parent / "results"
RHO = {"SSA270": cr.RHO_SS_304, "CS88": cr.RHO_STEEL, "RIGID": cr.RHO_SS_304}
TARGET_OHM = 1e-3  # <= 1 mohm a face as set (research/bonding criterion, ours)
MIN_POINTS = 4  # >= 4 points a face (same criterion)
RIDGE_LEN_MM = 1.0  # length of one knurl ridge tooth (ours)
RING_R_M = 4.0e-3  # teeth on a ring of 4 mm radius under a 13 mm head (ours)
WEEB_PUBLISHED_MOHM = (0.43, 0.59)  # S08 (research/bonding)
# Setting force at the head face, published:
# H-Lock 6.4 steel structural blind rivet (JC Fasteners datasheet A2D57G), F-max by grip: 8.9 kN
# (1.5-3.5 mm), 10.2 kN (2.8-4.8), 10.6 kN (3.4-6.8); Huck BV4500 battery tool pull up to 20 kN.
SET_FORCE_N = {"H-Lock 6.4 F-max, grip 1.5-3.5": 8900.0, "grip 3.4-6.8": 10600.0}
TOOL_MAX_N = 20000.0


def tooth_resistance(bare_m2: float, rho_tooth: float) -> float:
    """One tooth: Holm constriction of an equal-area circle of bare metal (ohm); inf if none."""
    if bare_m2 <= 0:
        return math.inf
    return cr.constriction_resistance(cr.RHO_AL_6063, rho_tooth, math.sqrt(bare_m2 / math.pi))


def face_resistance(r_tooth: float, n: int, rho_tooth: float, ring_r: float = RING_R_M) -> float:
    """n teeth in parallel plus Greenwood's cluster term for a ring of radius ring_r (ohm)."""
    return r_tooth / n + (cr.RHO_AL_6063 + rho_tooth) / (4.0 * ring_r)


def fewest_teeth(r_tooth: float, rho_tooth: float, target: float = TARGET_OHM) -> int:
    for n in range(1, 1000):
        if face_resistance(r_tooth, n, rho_tooth) <= target:
            return n
    return 10**6


def at(xs: list[float], ys: list[float], x: float) -> float:
    for i in range(len(xs) - 1):
        if xs[i] <= x <= xs[i + 1] and xs[i + 1] > xs[i]:
            return ys[i] + (ys[i + 1] - ys[i]) * (x - xs[i]) / (xs[i + 1] - xs[i])
    return math.nan


def per_tooth(r: dict[str, Any]) -> tuple[float, float]:
    """(force N, bare area m2) of one tooth: a ridge's per-mm figures times its length."""
    k = RIDGE_LEN_MM if r["case"]["shape"] == "ridge" else 1.0
    return k, k * 1e-6


def design(r: dict[str, Any], depth_mm: float) -> dict[str, float]:
    """At one tip depth: per-tooth force, bare area and resistance, and the fewest teeth."""
    kf, ka = per_tooth(r)
    d = r["depth_mm"]
    f = at(d, r["f_n"], depth_mm) * kf
    a = at(d, r["bare_mm2"], depth_mm) * ka
    cd = r["crack_depth_mm"]
    rho = RHO[r["case"]["tooth"]]
    rt = tooth_resistance(a, rho) if cd is not None and depth_mm >= cd else math.inf
    n_e = fewest_teeth(rt, rho) if math.isfinite(rt) else 10**6
    n = max(n_e, MIN_POINTS)
    return {
        "depth_um": depth_mm * 1e3,
        "f_tooth_n": f,
        "bare_um2": a * 1e12,
        "r_tooth_mohm": rt * 1e3,
        "n_electrical": n_e,
        "n": n,
        "r_face_mohm": face_resistance(rt, n, rho) * 1e3,
        "f_face_n": n * f,
    }


def best(r: dict[str, Any]) -> dict[str, float]:
    """The depth (on the simulated increments) that needs the least force a face."""
    out: dict[str, float] | None = None
    for dm in r["depth_mm"]:
        if dm <= 0:
            continue
        x = design(r, dm)
        ok = math.isfinite(x["f_face_n"]) and x["n"] < 10**6
        if ok and (out is None or x["f_face_n"] < out["f_face_n"]):
            out = x
    return out or design(r, r["depth_mm"][-1])


def load(group: str) -> dict[str, Any]:
    path = RESULTS / f"tooth_{group}.json"
    return json.loads(path.read_text()) if path.exists() else {}


def h_tabor() -> float:
    """Tabor hardness of the model's 6063-T5 curve: 3 x flow stress at 8 % strain [MPa]."""
    from sim.materials import AL6063_T5

    return 3 * AL6063_T5.stress(0.08)


def meyer(r: dict[str, Any], d: float) -> dict[str, float]:
    """FE force at tip depth d [mm] against Meyer (HB 60) and Tabor, and mean contact pressure."""
    f = at(r["depth_mm"], r["f_n"], d)
    a = at(r["depth_mm"], r["contact_r_mm"], d)
    fh = cr.H_6063_T5 * 1e-6 * cr.VICKERS_AREA * d**2
    ft = h_tabor() * cr.VICKERS_AREA * d**2
    return {
        "f": f,
        "f_hb": fh,
        "f_tabor": ft,
        "a_d": a / d,
        "p_h": f / (math.pi * a**2) / h_tabor(),
    }


def ball(b: dict[str, Any], load_n: float) -> dict[str, float]:
    """Residual impression at load_n from the loaded ball run.

    The unloading step does not converge in this build (contact release after large plastic
    strain), so the residual is the loaded depth, extrapolated to load_n on the last increments'
    slope, less Hertz's elastic recovery 3 P / (4 E* a); the diameter is the loaded contact's.
    """
    d, f, rc = b["depth_mm"], b["f_n"], b["contact_r_mm"]
    k = (f[-1] - f[-6]) / (d[-1] - d[-6])
    d_p = d[-1] + (load_n - f[-1]) / k
    a = rc[-1]
    e_star = 1 / ((1 - 0.33**2) / 69_000 + (1 - 0.22**2) / 600_000)  # 6061 on WC (ours)
    rec = 3 * load_n / (4 * e_star * a)
    return {
        "f_peak": f[-1],
        "d_peak": d[-1],
        "d_load": d_p,
        "recovery": rec,
        "residual_depth": d_p - rec,
        "diameter": 2 * a,
        "crack_f": b["crack_f_n"] if b["crack_f_n"] is not None else math.nan,
    }


def checks() -> None:
    """R2: the Meyer/Tabor closed form (uncoated) and the published ball test (coated)."""
    m = load("meyer").get("pyramid_rigid_uncoated")
    if m:
        print("Meyer/Tabor: depth um | FE N | HB 60 N, diff | Tabor N, diff | a/d | p_mean/H_Tabor")
        for d in (0.010, 0.030, 0.050):
            x = meyer(m, d)
            f, fh, ft = x["f"], x["f_hb"], x["f_tabor"]
            print(
                f"  {d * 1e3:.0f} | {f:.2f} | {fh:.2f}, {f / fh - 1:+.1%} | {ft:.2f}, "
                f"{f / ft - 1:+.1%} | {x['a_d']:.2f} | {x['p_h'] - 1:+.1%}"
            )
    b = load("ball").get("ball_load")
    if b:
        from sim.tooth_cases import BALL_TEST

        x = ball(b, BALL_TEST["load_n"])
        pd, pw = BALL_TEST["depth_um"], BALL_TEST["width_um"]
        rd, rw = x["residual_depth"] * 1e3, x["diameter"] * 1e3
        print(
            f"Ball 1.59 mm WC, 6061-T6 + 8.71 um layer: last converged {x['f_peak']:.0f} N at "
            f"{x['d_peak'] * 1e3:.1f} um; layer cracked through at {x['crack_f']:.0f} N"
        )
        print(
            f"  at 800 N: loaded depth {x['d_load'] * 1e3:.1f} um (extrapolated), elastic recovery "
            f"{x['recovery'] * 1e3:.1f} um; residual depth {rd:.1f} um vs {pd} published "
            f"({rd / pd - 1:+.1%}); diameter {rw:.0f} um vs {pw} ({rw / pw - 1:+.1%})"
        )


def sensitivities() -> None:
    """The base case (stainless pyramid, 25 um layer) against its varied assumptions, at 50 um."""
    base = load("teeth").get("pyramid_stainless_ox25")
    sens = load("sens")
    if not base or not sens:
        return
    print("sensitivity | crack-through um / N | F at 50 um N | bare um2 | R tooth mohm")
    for k, r in [("base", base), *sens.items()]:
        x = design(r, 0.050)
        print(
            f"  {k} | {r['crack_depth_mm'] * 1e3:.1f} / {r['crack_f_n']:.1f} | "
            f"{x['f_tooth_n']:.1f} | {x['bare_um2']:.0f} | {x['r_tooth_mohm']:.2f}"
        )


def main() -> None:
    checks()
    sensitivities()
    teeth = load("teeth")
    print("closed form (criterion.py): one stainless Vickers point 50 um through 25 um")
    rp = cr.embedded_point_resistance(50e-6, 25e-6, cr.RHO_SS_304)
    print(f"  {rp * 1e3:.2f} mohm a point, four {rp / 4 * 1e3:.2f} mohm (WEEB 0.43-0.59 published)")
    print("case | crack um / N | at 50 um: F N, bare um2, R mohm, n (electrical), R face, F face N")
    rows = []
    for k, r in teeth.items():
        x = design(r, 0.050)
        b = best(r)
        cd, cf = r["crack_depth_mm"], r["crack_f_n"]
        kf, _ = per_tooth(r)
        crack = f"{cd * 1e3:.1f} / {cf * kf:.1f}" if cd is not None else "none"
        print(
            f"{k} | {crack} | {x['f_tooth_n']:.1f}, {x['bare_um2']:.0f}, {x['r_tooth_mohm']:.2f}, "
            f"{x['n']} ({x['n_electrical']}), {x['r_face_mohm']:.2f}, {x['f_face_n']:.0f} | least: "
            f"{b['depth_um']:.0f} um, n {b['n']}, {b['f_face_n']:.0f} N"
        )
        rows.append((k, x, b))
    w = teeth.get("pyramid_stainless_ox25")
    if w:
        x = design(w, 0.050)
        four = face_resistance(x["r_tooth_mohm"] * 1e-3, 4, cr.RHO_SS_304) * 1e3
        print(
            f"WEEB check: four simulated stainless pyramids, 50 um through 25 um: {four:.2f} mohm "
            f"(closed form {rp / 4 * 1e3:.2f}, published {WEEB_PUBLISHED_MOHM})"
        )
    if rows:
        worst = max(max(x["f_face_n"], b["f_face_n"]) for _, x, b in rows)
        f_set = min(SET_FORCE_N.values())
        print(
            f"R4: setting force >= {f_set:.0f} N (published F-max), tool <= {TOOL_MAX_N:.0f} N; "
            f"largest force a face above {worst:.0f} N: margin {f_set / worst:.1f} x"
        )
        for k, x, b in rows:
            m50, mb = f_set / x["f_face_n"], f_set / b["f_face_n"]
            print(f"  {k}: margin at 50 um {m50:.1f} x, at least force {mb:.1f} x")


if __name__ == "__main__":
    main()
