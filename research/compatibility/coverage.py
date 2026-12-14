"""Coverage of candidate blind-fastener envelopes over today's US module frames x tracker rails.

Reads modules.csv, trackers.csv and envelopes.csv beside this file and prints the pairing map,
First Solar's US share three ways, and, for each envelope (and the two-variant pair E2 + E5),
the share of the market it fits: by module, by tracker and by module x tracker pairing, at
First Solar's base, central and upper shares. Vertical envelopes go through the bottom flange
and the tracker rail; horizontal ones go along First Solar's side path (a slot in the back-rail
web or frame wall and the tracker's bracket on both sides). Standard library only:

    python3 -I research/compatibility/coverage.py

Every rule constant below is ours (an engineer's reading, not a test); see README.md.
"""

from __future__ import annotations

import csv
import sys
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent

# Ours: diametral clearance a blind fastener's body needs in a hole (ISO 273 fine is ~0.2-0.4).
BODY_CLEARANCE_MM = 0.2
# Ours: land the blind side must bear on beyond each end of a slot.
BEARING_LAND_MM = 2.5

# Upper estimate of First Solar's share of 2025 US utility-scale capacity (derived, README):
# modules sold in 2025 [C5] x US share of net sales [C5] / US utility-scale installs 2025 [C6].
FS_SOLD_GW = 17.5
FS_US_SALES_MUSD = 4994.679
FS_ALL_SALES_MUSD = 5219.376
US_UTILITY_2025_GW = 34.7
# The same bound for 2024 (derived): 14.1 GW sold [C33] x 93 % US share of net sales [C33]
# / 41.4 GWdc US utility-scale installs 2024 [C34].
FS_SOLD_2024_GW = 14.1
FS_US_FRAC_2024 = 0.93
US_UTILITY_2024_GW = 41.4

# Installed thin-film share of US utility-scale capacity (thin film taken as First Solar, ours):
# 2024 21 % [C4] of ~30 GWac [C32]; 2025 14 % [C32] of the 27.8 GWac with a known module type [C32].
TF_2024_PCT = 21.0
AC_2024_GW = 30.0
TF_2025_PCT = 14.0
AC_2025_GW = 27.8

# The pair of envelopes offered as a two-variant line.
TWO_VARIANTS = ("E2", "E5")


@dataclass(frozen=True)
class Envelope:
    id: str
    name: str
    body_d: float
    body_w: float | None
    grip_min: float
    grip_max: float
    blind_d: float
    blind_h: float
    axis: str


def num(text: str) -> float | None:
    """A CSV number, or None where the figure is not published."""
    try:
        return float(text)
    except ValueError:
        return None


def load(name: str) -> list[dict[str, str]]:
    with (HERE / name).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def envelopes() -> list[Envelope]:
    return [
        Envelope(
            r["id"],
            r["name"],
            float(r["body_d_mm"]),
            num(r["body_w_mm"]),
            float(r["grip_min_mm"]),
            float(r["grip_max_mm"]),
            float(r["blind_d_mm"]),
            float(r["blind_h_mm"]),
            r["axis"],
        )
        for r in load("envelopes.csv")
    ]


def holes(text: str) -> list[tuple[float, float]]:
    """Slots as (width, length): '10x7@400;14x9@1400' -> [(7, 10), (9, 14)]."""
    out: list[tuple[float, float]] = []
    for part in text.split(";"):
        size = part.split("@")[0].strip()
        dims = [num(d) for d in size.split("x")]
        if len(dims) == 2 and dims[0] is not None and dims[1] is not None:
            out.append((min(dims[0], dims[1]), max(dims[0], dims[1])))
    return out


def frame_hole(m: dict[str, str], e: Envelope) -> tuple[float, float] | None:
    """The first frame hole the envelope passes through and bears around, or None."""
    if m["hole_axis"] != e.axis:
        return None
    clearance = num(m["clearance_mm"])
    radial = num(m["radial_room_mm"])
    if clearance is None or radial is None or e.blind_h > clearance or e.blind_d / 2 > radial:
        return None
    for w, length in holes(m["holes"]):
        passes = e.body_d + BODY_CLEARANCE_MM <= w
        if e.body_w is not None:
            passes = passes and e.body_w + BODY_CLEARANCE_MM <= length
        if passes and e.blind_d >= length + 2 * BEARING_LAND_MM:
            return (w, length)
    return None


def grip(m: dict[str, str], t: dict[str, str]) -> tuple[float, float] | None:
    parts = [num(m["flange_t_lo_mm"]), num(m["flange_t_hi_mm"])]
    parts += [num(t["rail_t_lo_mm"]), num(t["rail_t_hi_mm"])]
    if any(p is None for p in parts):
        return None
    f_lo, f_hi, r_lo, r_hi = (p or 0.0 for p in parts)
    return (f_lo + r_lo, f_hi + r_hi)


def side_grip(m: dict[str, str], t: dict[str, str]) -> tuple[float, float] | None:
    """First Solar side path: the module's part plus the tracker bracket's wall on each side."""
    parts = [num(m["side_grip_lo_mm"]), num(m["side_grip_hi_mm"])]
    parts += [num(t["fs7_bracket_t_lo_mm"]), num(t["fs7_bracket_t_hi_mm"])]
    if any(p is None for p in parts):
        return None
    m_lo, m_hi, b_lo, b_hi = (p or 0.0 for p in parts)
    return (m_lo + 2 * b_lo, m_hi + 2 * b_hi)


def has_side_bracket(m: dict[str, str]) -> bool:
    """Only Series 7 is held by a tracker bracket on both sides of a slotted web [C15]; Series 6
    Plus is held by tongue clamps under the frame, with no tracker wall beside the slot [C16]."""
    return "Series 7" in m["model"]


def fits(m: dict[str, str], t: dict[str, str], e: Envelope) -> bool:
    if e.axis == "horizontal":
        if not has_side_bracket(m):
            return False
        # The bracket's slots line up with the module's by First Solar's rule [C15], so the
        # frame slot is the binding hole.
        sg = side_grip(m, t)
        return (
            frame_hole(m, e) is not None
            and t["fs7_bracket"] == "yes"
            and sg is not None
            and e.grip_min <= sg[0]
            and sg[1] <= e.grip_max
        )
    rail_hole = num(t["rail_hole_w_mm"])
    g = grip(m, t)
    return (
        frame_hole(m, e) is not None
        and t["hole_option"] == "yes"
        and rail_hole is not None
        and e.body_d + BODY_CLEARANCE_MM <= rail_hole
        and g is not None
        and e.grip_min <= g[0]
        and g[1] <= e.grip_max
    )


def coverage(
    mods: list[dict[str, str]], trks: list[dict[str, str]], es: list[Envelope]
) -> tuple[float, float, float]:
    """(by module %, by tracker %, by module x tracker %) of the pairings any of es fits,
    shares taken as independent."""
    sm = {m["id"]: float(m["share_pct"]) for m in mods}
    st = {t["id"]: float(t["share_pct"]) for t in trks}
    ok = {(m["id"], t["id"]) for m in mods for t in trks if any(fits(m, t, e) for e in es)}
    by_m = sum(s for k, s in sm.items() if any(p[0] == k and st[p[1]] > 0 for p in ok))
    by_t = sum(s for k, s in st.items() if any(p[1] == k and sm[p[0]] > 0 for p in ok))
    joint = sum(sm[a] * st[b] for a, b in ok)
    return (
        100 * by_m / sum(sm.values()),
        100 * by_t / sum(st.values()),
        100 * joint / (sum(sm.values()) * sum(st.values())),
    )


def with_thin_film_share(mods: list[dict[str, str]], pct: float) -> list[dict[str, str]]:
    """Rescale module shares so thin film (CdTe) totals pct and c-Si the rest."""
    tf = sum(float(m["share_pct"]) for m in mods if "CdTe" in m["tech"])
    si = sum(float(m["share_pct"]) for m in mods if "CdTe" not in m["tech"])
    out = []
    for m in mods:
        s = float(m["share_pct"])
        s = s * pct / tf if "CdTe" in m["tech"] else s * (100 - pct) / si
        out.append({**m, "share_pct": f"{s:.4f}"})
    return out


def coverage_table(mods: list[dict[str, str]], trks: list[dict[str, str]]) -> list[str]:
    rows = [
        "| Envelope | Body / grip / blind side (mm) | By module % | By tracker % "
        "| Module x tracker % | Basis |",
        "|---|---|---|---|---|---|",
    ]
    es = envelopes()
    for e in es:
        bm, bt, j = coverage(mods, trks, [e])
        body = f"strip {e.body_d:g} x {e.body_w:g}" if e.body_w else f"d {e.body_d:g}"
        rows.append(
            f"| {e.id} {e.name} | {body}; grip {e.grip_min:g}-{e.grip_max:g}; "
            f"blind d {e.blind_d:g} x h {e.blind_h:g}; {e.axis} | {bm:.1f} | {bt:.1f} | {j:.1f} "
            "| derived: coverage.py |"
        )
    pair = [e for e in es if e.id in TWO_VARIANTS]
    bm, bt, j = coverage(mods, trks, pair)
    rows.append(
        f"| {' + '.join(TWO_VARIANTS)} two variants | either envelope | {bm:.1f} | {bt:.1f} "
        f"| {j:.1f} | derived: coverage.py |"
    )
    return rows


def pairing_table(mods: list[dict[str, str]], trks: list[dict[str, str]]) -> list[str]:
    rows = [
        "| Module | Tracker | Grip: flange + rail (mm) | Frame hole (mm) | Rail hole (mm) "
        "| Blind-side room (mm) | Basis |",
        "|---|---|---|---|---|---|---|",
    ]
    for m in mods:
        for t in trks:
            if float(m["share_pct"]) <= 0 or float(t["share_pct"]) <= 0 or t["id"] == "T6":
                continue
            side = m["hole_axis"] == "horizontal"
            g = side_grip(m, t) if side else grip(m, t)
            gtext = f"{g[0]:.1f}-{g[1]:.1f}" if g else "not known"
            if side and has_side_bracket(m):
                gtext += " (side path, both bracket walls)"
            elif side:
                gtext = f"{m['side_grip_lo_mm']} wall; no tracker wall beside the slot"
            hs = holes(m["holes"])
            htext = f"{hs[0][1]:g} x {hs[0][0]:g}" if hs else "not published"
            if side:
                htext += " (side slot)"
            rail = t["rail_hole_w_mm"] or "n/a"
            if side:
                rail = "bracket slot = frame slot" if t["fs7_bracket"] == "yes" else "not known"
                if not has_side_bracket(m):
                    rail = "tongue clamp under the frame"
            room = m["clearance_mm"] or "n/a"
            rows.append(
                f"| {m['id']} {m['maker']} | {t['id']} {t['maker']} | {gtext} | {htext} "
                f"| {rail} | {room} | derived from the CSVs (ours where they say so) |"
            )
    return rows


def first_solar_upper_pct() -> float:
    return 100 * FS_SOLD_GW * FS_US_SALES_MUSD / FS_ALL_SALES_MUSD / US_UTILITY_2025_GW


def first_solar_shipped_2024_pct() -> float:
    return 100 * FS_SOLD_2024_GW * FS_US_FRAC_2024 / US_UTILITY_2024_GW


def first_solar_central_pct() -> float:
    """Installed share over 2024-2025, weighted by each year's utility-scale capacity."""
    tf = TF_2024_PCT * AC_2024_GW + TF_2025_PCT * AC_2025_GW
    return tf / (AC_2024_GW + AC_2025_GW)


def share_table() -> list[str]:
    return [
        "| First Solar share of US utility-scale | 2024 % | 2025 % | Basis |",
        "|---|---|---|---|",
        f"| Installed (thin film, LBNL) | {TF_2024_PCT:.1f} | {TF_2025_PCT:.1f} "
        "| published [C4] [C32]; thin film taken as First Solar (ours) |",
        f"| Modules sold to the US / utility installs | {first_solar_shipped_2024_pct():.1f} "
        f"| {first_solar_upper_pct():.1f} "
        "| derived: [C33] [C34] [C5] [C6]; a ceiling, sales lead installs |",
        f"| Central used: installed 2024-2025, capacity-weighted | "
        f"{first_solar_central_pct():.1f} | {first_solar_central_pct():.1f} "
        "| derived: coverage.py from [C4] [C32] |",
    ]


def main() -> int:
    mods, trks = load("modules.csv"), load("trackers.csv")
    print("Pairing map (module x tracker with a published or estimated share > 0):")
    print("\n".join(pairing_table(mods, trks)))
    print()
    print("First Solar's share, three ways:")
    print("\n".join(share_table()))
    print()
    print("Coverage, base shares (modules: LBNL 2024, c-Si 79 % / thin film 21 %; trackers: 2025):")
    print("\n".join(coverage_table(mods, trks)))
    fc = first_solar_central_pct()
    print()
    print(f"Coverage, First Solar at the central {fc:.1f} % (installed 2024-2025, derived):")
    print("\n".join(coverage_table(with_thin_film_share(mods, fc), trks)))
    fs = first_solar_upper_pct()
    print()
    print(f"Coverage, First Solar at its upper estimate of {fs:.1f} % (derived):")
    print("\n".join(coverage_table(with_thin_film_share(mods, fs), trks)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
