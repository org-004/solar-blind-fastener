"""Coverage of candidate blind-fastener envelopes over today's US module frames x tracker rails.

Reads modules.csv, trackers.csv and envelopes.csv beside this file and prints the pairing map
and, for each envelope, the share of the market it fits: by module, by tracker and by
module x tracker pairing. Standard library only:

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


@dataclass(frozen=True)
class Envelope:
    id: str
    name: str
    body_d: float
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
        if e.body_d + BODY_CLEARANCE_MM <= w and e.blind_d >= length + 2 * BEARING_LAND_MM:
            return (w, length)
    return None


def grip(m: dict[str, str], t: dict[str, str]) -> tuple[float, float] | None:
    parts = [num(m["flange_t_lo_mm"]), num(m["flange_t_hi_mm"])]
    parts += [num(t["rail_t_lo_mm"]), num(t["rail_t_hi_mm"])]
    if any(p is None for p in parts):
        return None
    f_lo, f_hi, r_lo, r_hi = (p or 0.0 for p in parts)
    return (f_lo + r_lo, f_hi + r_hi)


def fits(m: dict[str, str], t: dict[str, str], e: Envelope) -> bool:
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
    mods: list[dict[str, str]], trks: list[dict[str, str]], e: Envelope
) -> tuple[float, float, float]:
    """(by module %, by tracker %, by module x tracker %), shares taken as independent."""
    sm = {m["id"]: float(m["share_pct"]) for m in mods}
    st = {t["id"]: float(t["share_pct"]) for t in trks}
    ok = {(m["id"], t["id"]) for m in mods for t in trks if fits(m, t, e)}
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
    for e in envelopes():
        bm, bt, j = coverage(mods, trks, e)
        rows.append(
            f"| {e.id} {e.name} | d {e.body_d:g}; grip {e.grip_min:g}-{e.grip_max:g}; "
            f"blind d {e.blind_d:g} x h {e.blind_h:g} | {bm:.1f} | {bt:.1f} | {j:.1f} "
            "| derived: coverage.py |"
        )
    return rows


def pairing_table(mods: list[dict[str, str]], trks: list[dict[str, str]]) -> list[str]:
    rows = [
        "| Module | Tracker | Grip: flange + rail (mm) | Frame hole (mm) | Rail hole (mm) "
        "| Room above flange (mm) | Basis |",
        "|---|---|---|---|---|---|---|",
    ]
    for m in mods:
        for t in trks:
            if float(m["share_pct"]) <= 0 or float(t["share_pct"]) <= 0 or t["id"] == "T6":
                continue
            g = grip(m, t) if m["hole_axis"] == "vertical" else None
            gtext = f"{g[0]:.1f}-{g[1]:.1f}" if g else "n/a (side-slot clip)"
            hs = holes(m["holes"])
            htext = f"{hs[0][1]:g} x {hs[0][0]:g}" if hs else "none in the bottom flange"
            if m["hole_axis"] == "vertical" and not hs:
                htext = "not published"
            rail = t["rail_hole_w_mm"] or "n/a"
            room = m["clearance_mm"] or "n/a"
            rows.append(
                f"| {m['id']} {m['maker']} | {t['id']} {t['maker']} | {gtext} | {htext} "
                f"| {rail} | {room} | derived from the CSVs (ours where they say so) |"
            )
    return rows


def first_solar_upper_pct() -> float:
    return 100 * FS_SOLD_GW * FS_US_SALES_MUSD / FS_ALL_SALES_MUSD / US_UTILITY_2025_GW


def main() -> int:
    mods, trks = load("modules.csv"), load("trackers.csv")
    print("Pairing map (module x tracker with a published or estimated share > 0):")
    print("\n".join(pairing_table(mods, trks)))
    print()
    print("Coverage, base shares (modules: LBNL 2024, c-Si 79 % / thin film 21 %; trackers: 2025):")
    print("\n".join(coverage_table(mods, trks)))
    fs = first_solar_upper_pct()
    print()
    print(f"Coverage, First Solar at its upper estimate of {fs:.1f} % (derived):")
    print("\n".join(coverage_table(with_thin_film_share(mods, fs), trks)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
