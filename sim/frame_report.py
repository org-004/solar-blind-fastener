"""Tables for sim/README.md ("One-part blind side against today's joint") from run 721's results.

The gate (task 721): a one-part blind side must not be weaker than today's joint on the same
flange in the same model.

- Match ratio at F: the force at which the candidate's permanent set equals the set the lockbolt's
  16.8 mm head takes at F, divided by F; F = 1,621 N (790 / 1,400 mm spans) and 1,216 N (400 mm).
  It passes at >= 1.0. ">=" when the candidate's run ended before its set reached the lockbolt's.
- Peak >= 1.2 x 1,621 N (ours, for model error). ">=" when the run ended with the force rising.

Permanent set is run 712's estimate (sim/blindside_report.py): unloading parallel to the first,
linear loading line. Reads sim/results/frame_<group>.json and, for run 712's 80 mm model,
blindside_baseline.json and blindside_families.json.
Run: `.venv/bin/python -m sim.frame_report` (prints every table; `--json` the rows).
"""

from __future__ import annotations

import argparse
import json
from typing import Any

from sim import frame_cases as fc
from sim.blindside_cases import F_400, F_RATED, RESULTS, describe
from sim.blindside_report import cross, elastic, set_curve

PEAK_GATE = 1.2 * F_RATED  # [N] (ours)
FORCES = (F_RATED, F_400)


def load() -> dict[str, dict[str, Any]]:
    """Travel runs by case label: the run's row with its inputs (`inputs`)."""
    out: dict[str, dict[str, Any]] = {}
    for name, rename in (
        ("blindside_baseline", {"lockbolt_head_d16.8": "lockbolt_L80_edge"}),
        ("blindside_families", {"bar_w6_l16_across": "bar_l16_across_L80_edge"}),
    ):
        data = json.loads((RESULTS / f"{name}.json").read_text())
        for r in data["cases"]:
            if r["kind"] == "travel" and r["case"] in rename:
                out[rename[r["case"]]] = r | {"inputs": data["inputs"][r["case"]], "run": "712"}
    for path in sorted(RESULTS.glob("frame_*.json")):
        data = json.loads(path.read_text())
        for r in data["cases"]:
            out[r["case"]] = r | {"inputs": data["inputs"].get(r["case"], {}), "run": "721"}
    return out


def set_at(r: dict[str, Any], f: float) -> float | None:
    """The estimated permanent set when the run first reaches force f [mm] (None: never)."""
    c = r["curve"]
    return cross(c["f_n"], set_curve(c), f)


def force_at_set(r: dict[str, Any], s: float) -> tuple[float, bool]:
    """(force at which the estimated set first reaches s, reached); else (largest force, False)."""
    c = r["curve"]
    got = cross(set_curve(c), c["f_n"], s)
    return (got, True) if got is not None else (max(c["f_n"]), False)


def ratio(cand: dict[str, Any], ref: dict[str, Any], f: float) -> tuple[float | None, bool]:
    """(match ratio at f against the lockbolt run ref, exact); (None, _) if ref never reaches f."""
    s = set_at(ref, f)
    if s is None:
        return None, False
    fc_, exact = force_at_set(cand, s)
    return fc_ / f, exact


def peak(r: dict[str, Any]) -> tuple[float, bool]:
    """(peak force, exact): not exact when the run ended with the force still rising."""
    return float(r["peak_n"]), r["limit"] not in ("end of travel", "solver stopped")


def fmt_ratio(v: tuple[float | None, bool]) -> str:
    x, exact = v
    return "-" if x is None else f"{'' if exact else '>= '}{x:.2f}"


def fmt_peak(r: dict[str, Any]) -> str:
    p, exact = peak(r)
    ok = "pass" if p >= PEAK_GATE else ("open" if not exact else "FAIL")
    return f"{'' if exact else '>= '}{p / 1000:.2f} ({ok})"


def fmt(v: float | None, d: int = 2) -> str:
    return "-" if v is None else f"{v:.{d}f}"


def boundary(rs: dict[str, dict[str, Any]]) -> str:
    models = [
        ("L80_edge", "80 mm, clamped at the flange's outer edge (run 712)"),
        ("L400_edge", "400 mm, clamped at the flange's outer edge"),
        ("L400_wall", "400 mm, wall modelled, clamped at the channel (**chosen**)"),
        ("L400_wallpin", "400 mm, wall modelled, pinned at the channel (bound)"),
    ]
    out = [
        "| Model | Lockbolt k kN/mm | Lockbolt set at 1.216 / 1.621 kN mm "
        "| Bar 16 x 6 set at 1.621 kN mm | Bar match ratio 1,621 / 1,216 N | Bar peak kN |",
        "|---|---|---|---|---|---|",
    ]
    for key, label in models:
        lb, br = rs.get(f"lockbolt_{key}"), rs.get(f"bar_l16_across_{key}")
        if lb is None:
            out.append(f"| {label} | not run | | | | |")
            continue
        k = elastic(lb["curve"])[0] / 1000
        sl = " / ".join(fmt(set_at(lb, f)) for f in (F_400, F_RATED))
        if br is None:
            out.append(f"| {label} | {k:.2f} | {sl} | not run | | |")
            continue
        rr = " / ".join(fmt_ratio(ratio(br, lb, f)) for f in FORCES)
        out.append(
            f"| {label} | {k:.2f} | {sl} | {fmt(set_at(br, F_RATED))} | {rr} | {fmt_peak(br)} |"
        )
    return "\n".join(out) + "\n"


def length(rs: dict[str, dict[str, Any]]) -> str:
    out = ["| Flange modelled mm | Far mesh | Force at 0.1 mm travel N |", "|---|---|---|"]
    rows = [(k, r) for k, r in rs.items() if k.endswith(("_elastic", "_elastic_far20"))]
    rows.sort(key=lambda kr: (kr[1]["inputs"]["length"], kr[1]["inputs"]["n_far"]))
    for _, r in rows:
        inp = r["inputs"]
        out.append(f"| {2 * inp['length']:g} | {inp['n_far']} | {r['curve']['f_n'][-1]:.0f} |")
    return "\n".join(out) + "\n"


def lockbolts(rs: dict[str, dict[str, Any]]) -> str:
    out = [
        "| Flange | Case | k kN/mm | Travel at 1.621 kN mm | Set at 1.216 / 1.621 kN mm "
        "| Peak kN |",
        "|---|---|---|---|---|---|",
    ]
    for fl in fc.FLANGES:
        key = lockbolt_case(fl)
        r = rs.get(key)
        if r is None:
            out.append(f"| {fl} | {key} | not run | | | |")
            continue
        c = r["curve"]
        sl = " / ".join(fmt(set_at(r, f)) for f in (F_400, F_RATED))
        out.append(
            f"| {fl} | {key} | {elastic(c)[0] / 1000:.2f} "
            f"| {fmt(cross(c['f_n'], c['u_mm'], F_RATED))} | {sl} | {fmt_peak(r)} |"
        )
    return "\n".join(out) + "\n"


def lockbolt_case(fl: str) -> str:
    return "lockbolt_L400_wall" if fl == "t1.7_T5" else f"lockbolt_{fl}"


def cand_case(name: str, fl: str) -> str:
    if fl == "t1.7_T5":
        return "bar_l16_across_L400_wall" if name == "bar_l16_across" else name
    return f"{name}_{fl}"


DEPLOY = {
    "bar": "sleeve slit in two; the strips fold out as two legs (two-leg fold)",
    "legs": "sleeve slit in four; the strips fold out as four legs (four-leg fold)",
}


def sweep(rs: dict[str, dict[str, Any]]) -> str:
    ref = rs.get("lockbolt_L400_wall")
    out = [
        "| Footprint | Reach along / across mm | Outside slot mm2 | Clear of wall fillet mm "
        "| Stands before setting mm | Fits | Set at 1.621 kN mm | Match ratio 1,621 / 1,216 N "
        "| Peak kN (>= 1.95) |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    items = list(fc.SWEEP.items()) + list(fc.SWEEP_UNRUN.items())
    for name, b in items:
        f = fc.fit(b)
        d = describe(b)
        head = (
            f"| {name} | {f['reach_along_mm']} / {f['reach_across_mm']} "
            f"| {d['area_outside_slot_mm2']} | {f['clear_of_wall_mm']} "
            f"| {f['stands_above_flange_mm']} | {'yes' if f['fits'] else 'no'} "
        )
        r = rs.get(cand_case(name, "t1.7_T5"))
        if r is None or ref is None:
            why = "not run: does not fit" if not f["fits"] else "not run"
            out.append(head + f"| {why} | | |")
            continue
        rr = " / ".join(fmt_ratio(ratio(r, ref, F)) for F in FORCES)
        out.append(head + f"| {fmt(set_at(r, F_RATED))} | {rr} | {fmt_peak(r)} |")
    return "\n".join(out) + "\n"


def flanges(rs: dict[str, dict[str, Any]]) -> str:
    out = [
        "| Footprint | Flange | Lockbolt set at 1.621 kN mm | Set at 1.621 kN mm "
        "| Match ratio 1,621 / 1,216 N | Peak kN (>= 1.95) |",
        "|---|---|---|---|---|---|",
    ]
    for name in ("bar_l16_across", fc.BEST, f"{fc.BEST_LEGS}_legs"):
        for fl in fc.FLANGES:
            r, ref = rs.get(cand_case(name, fl)), rs.get(lockbolt_case(fl))
            if r is None or ref is None:
                out.append(f"| {name} | {fl} | not run | | | |")
                continue
            rr = " / ".join(fmt_ratio(ratio(r, ref, F)) for F in FORCES)
            out.append(
                f"| {name} | {fl} | {fmt(set_at(ref, F_RATED))} | {fmt(set_at(r, F_RATED))} "
                f"| {rr} | {fmt_peak(r)} |"
            )
    return "\n".join(out) + "\n"


def legs(rs: dict[str, dict[str, Any]]) -> str:
    """R3's footprints with legs that bend, against the same footprints rigid."""
    ref = rs.get("lockbolt_L400_wall")
    out = [
        "| Footprint | Legs | Set at 1.621 kN mm | Match ratio 1,621 / 1,216 N "
        "| Peak kN (>= 1.95) |",
        "|---|---|---|---|---|",
    ]
    seen: set[str] = set()
    for name, b in fc.group_cases("legs").items():
        base = name.split("_legs")[0]
        rows = [] if base in seen else [(cand_case(base, "t1.7_T5"), "rigid (as run 712)")]
        seen.add(base)
        for key, what in [*rows, (name, "")]:
            r = rs.get(key)
            if not what:
                m = b.leg_metal
                assert m is not None
                what = f"{m.name}, Rp {m.rp:g} / Rm {m.rm:g} MPa, {b.bulb_h:g} mm"
            if r is None or ref is None:
                out.append(f"| {key} | {what} | not run | | |")
                continue
            rr = " / ".join(fmt_ratio(ratio(r, ref, F)) for F in FORCES)
            out.append(f"| {key} | {what} | {fmt(set_at(r, F_RATED))} | {rr} | {fmt_peak(r)} |")
    return "\n".join(out) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--json", action="store_true", help="print match ratios as JSON")
    a = ap.parse_args()
    rs = load()
    if a.json:
        rows = []
        for k, r in rs.items():
            row: dict[str, Any] = {"case": k, "peak_n": peak(r)[0], "peak_exact": peak(r)[1]}
            row["set_1621_mm"] = set_at(r, F_RATED)
            rows.append(row)
        print(json.dumps(rows, indent=1))
        return
    print("### R1: the flange's boundary (1.7 mm 6063-T5)\n\n" + boundary(rs))
    print("### R1: modelled length, lockbolt head, elastic\n\n" + length(rs))
    print("### R2: today's lockbolt on each flange (chosen model)\n\n" + lockbolts(rs))
    print("### R3: one-part footprints on 1.7 mm 6063-T5 (chosen model)\n\n" + sweep(rs))
    print("### R3: the same footprints with legs that bend (1.7 mm 6063-T5)\n\n" + legs(rs))
    print("### R4: run 712's bar and the best footprint on each flange\n\n" + flanges(rs))


if __name__ == "__main__":
    main()
