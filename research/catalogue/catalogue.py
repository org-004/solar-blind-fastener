"""Screen of catalogue 1/4-in structural blind rivets x one cheap added part, against the lockbolt.

Run: python3 -I research/catalogue/catalogue.py
Reads rivets.csv, parts.csv, prices.csv and pullout.csv here, and research/cost (707) for the part
price and set time a fastener must beat. For each rivet x added-part pair it prints the part
price at 60,000 a year, the set time by robot and crew, the margin against cost.py's largest
part price P (lockbolt bought at 1,000,000 and at 60,000; T = 2 and 5 s), and the gates:
holding (first-order closed form in a 6063-T5 flange over the 7 x 10 slot, and the published
pull-out), bonding (702),
capture (704), galvanic limit (702) and fit to envelope E2 (697). Holding is first-order only:
closed forms, no finite elements (700's method comes later).
"""

import csv
import importlib.util
import math
import os
import sys
from dataclasses import dataclass
from types import ModuleType

HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name: str, *path: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, "..", *path))
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


COST = _load("cost", "cost", "cost.py")

Q = 60_000  # fasteners a year at 10 MW (program)
Q_VOLUME = 1_000_000  # an EPC's lockbolt buy (707)
F_UPLIFT = 1621.0  # N a fastener at the 790 / 1,400 mm span, 1.5 x test load (library)
F_UPLIFT_400 = 1216.0  # N at the 400 mm span (library)
T_FLANGE = (1.5, 2.0)  # mm, 6063-T5 frame flange (task); the verdict uses the thinner
FTU_6063_T5 = 152.0  # MPa, ADM minimum (22 ksi, extrusions); ours: not re-read this run
SLOT_W, SLOT_L = 7.0, 10.0  # mm, frame bottom-flange slot (697)
E2_BODY_MAX, E2_GRIP, E2_BLIND_D = 6.6, (2.2, 6.2), 16.0  # mm (697)
CAPTURE = (3.7, 1.4)  # mm lateral / along a vision robot needs beyond a bolt's play (704)
BOND_POINTS = 4  # points a face (702's criterion)
GALVANIC_LIMIT = 0.6  # V between metals in contact (UL 2703, 702)
ANODIC = {"al": 0.90, "steel_zn": 1.25, "steel": 0.85, "stainless": 0.50, "inert": math.nan}
FRAME_RAIL = (0.90, 1.20)  # anodic index of the aluminium frame and the galvanised rail (702)
T_SCREEN = (2.0, 5.0)


def read(name: str) -> list[dict[str, str]]:
    with open(os.path.join(HERE, name), newline="") as f:
        return list(csv.DictReader(f))


# --- holding, first-order closed forms ---


def slot_fraction(d: float, n: int = 3600) -> float:
    """Share of a bearing circle of diameter d (mm) that lies over metal around a SLOT_W x SLOT_L
    stadium slot: the part of the perimeter that can be pulled over (not through) the slot."""
    r, half = d / 2, (SLOT_L - SLOT_W) / 2
    out = 0
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n
        x, y = r * math.cos(a), r * math.sin(a)
        dx = max(abs(x) - half, 0.0)
        if math.hypot(dx, y) > SLOT_W / 2:
            out += 1
    return out / n


def pull_over(d: float, t: float, ftu: float = FTU_6063_T5) -> float:
    """N to pull a bearing of diameter d over the slot: ADM's screw pull-over form P = t D' Ftu
    (C = 1) with D' the share of d that bears on metal."""
    return slot_fraction(d) * d * t * ftu


def bearing(d: float, t: float, ftu: float = FTU_6063_T5) -> float:
    """N for the body bearing on the hole wall: 2 Ftu d t (ADM bearing on a hole)."""
    return 2 * ftu * d * t


def plate_bending(w: float, t: float, fy: float, force: float = F_UPLIFT) -> float:
    """Margin of a plate of width w, thickness t, yield fy spanning the slot's length under the
    blind head: plastic moment w t^2 fy / 4 against force x SLOT_L / 4 (simply supported)."""
    return (w * t * t * fy / 4) / (force * SLOT_L / 4)


# --- price ---


def blind_slope() -> float:
    return float(COST.slope(COST_PRICES, "blind"))


def fit(rows: list[dict[str, str]], q: float, b: float) -> float:
    """Price each at q from the largest pack in rows, along price ~ Q^-b."""
    ref = max(rows, key=lambda r: float(r["pack_qty"]))
    return float(COST.each(ref) * (q / float(ref["pack_qty"])) ** -b)


def rivet_price(group: str, q: float = Q) -> float:
    return fit([r for r in COST_PRICES if r["group"] == group], q, blind_slope())


def part_price(group: str, q: float = Q) -> float:
    if not group:
        return 0.0
    if group == "stamped707":
        return float(COST.part_price(COST_INP, "(c1) stamped steel locating feature", q, "central"))
    rows = [r for r in PART_PRICES if r["group"] == group]
    b = COST.slope(rows, "part") if len(rows) > 1 else blind_slope()
    return fit(rows, q, b)


# --- one pair ---


@dataclass
class Pair:
    rivet: dict[str, str]
    part: dict[str, str]
    price: float
    margins: dict[tuple[str, float, str], float]  # (mode, T, lockbolt basis) -> P_max - price
    t_robot: float
    t_crew: float
    t_star: float  # largest robot set time that still saves against the volume lockbolt
    hold_cf: dict[float, float]  # flange t -> closed-form margin
    hold_pub: float  # published pull-out margin
    bond: bool
    capture: tuple[float, float]
    galvanic: float
    fit: str

    @property
    def name(self) -> str:
        return f"{self.rivet['id']} + {self.part['id']}"

    @property
    def price_ok(self) -> bool:
        return self.margins[("robot", self.t_robot, "1M")] >= 0

    @property
    def hold_ok(self) -> bool:
        return self.hold_cf[T_FLANGE[0]] >= 1 and self.hold_pub >= 1

    @property
    def capture_ok(self) -> bool:
        return self.capture[0] >= CAPTURE[0] and self.capture[1] >= CAPTURE[1]

    @property
    def galvanic_ok(self) -> bool:
        return self.galvanic <= GALVANIC_LIMIT

    def gates(self) -> dict[str, bool]:
        return {
            "price": self.price_ok,
            "holding": self.hold_ok,
            "bonding": self.bond,
            "capture": self.capture_ok,
            "galvanic": self.galvanic_ok,
            "fit": self.fit.startswith("yes"),
        }

    @property
    def all_ok(self) -> bool:
        return all(self.gates().values())


def published_pullout(rivet: dict[str, str], on_steel_plate: bool) -> float:
    """kN: the rivet's own published pull-out (steel sheet), else the highest published for a
    1/4-in blind rivet in the bearing material (aluminium of Rm <= 165 MPa as the frame; steel)."""
    if rivet["pullout_kn"] and on_steel_plate:  # every own value in rivets.csv is in steel sheet
        return float(rivet["pullout_kn"])
    rows = [r for r in PULLOUT if r["sheet"].startswith("steel" if on_steel_plate else "alum")]
    if not on_steel_plate:
        rows = [r for r in rows if float(r["rm_mpa"]) <= 165]
    return max(float(r["pullout_kn"]) for r in rows)


def p_max(mode: str, t: float, basis: str) -> float:
    lb = COST.lockbolt_price(COST_PRICES, Q_VOLUME if basis == "1M" else Q)
    return float(BE.p_max(mode, t, "central", lb))


def t_star(price: float) -> float:
    """Largest robot set time T (s) at which price still saves against the volume lockbolt."""
    lo, hi = 0.0, 30.0
    if p_max("robot", lo, "1M") < price:
        return 0.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if p_max("robot", mid, "1M") >= price else (lo, mid)
    return lo


def evaluate(rivet: dict[str, str], part: dict[str, str]) -> Pair:
    price = rivet_price(rivet["price_group"]) + part_price(part["price_group"])
    t_r, t_c = float(rivet["robot_set_s"]), float(rivet["crew_set_s"])
    margins = {
        (m, t, b): p_max(m, t, b) - price
        for m, ts in (("robot", (*T_SCREEN, t_r)), ("crew", (*T_SCREEN, t_c)))
        for t in ts
        for b in ("1M", "60k")
    }
    body = float(rivet["body_d_mm"])
    plate_w = float(part["blind_bearing_w_mm"])
    hold: dict[float, float] = {}
    for t in T_FLANGE:
        if plate_w > 0:
            frame = pull_over(plate_w, t)
            plate = plate_bending(
                plate_w, float(part["blind_bearing_t_mm"]), float(part["blind_bearing_fy_mpa"])
            )
            frame = min(frame, plate * F_UPLIFT)
        else:
            frame = pull_over(float(rivet["blind_d_mm"]), t)
        hold[t] = min(frame, bearing(body, t), 1000 * float(rivet["tensile_min_kn"])) / F_UPLIFT
    pub = 1000 * published_pullout(rivet, plate_w > 0) / F_UPLIFT
    cap = (
        (SLOT_W - body) / 2 + float(part["capture_lat_mm"]),
        (SLOT_L - body) / 2 + float(part["capture_along_mm"]),
    )
    idx = [ANODIC[rivet["galvanic"]]] + (
        [ANODIC[part["galvanic"]]] if part["galvanic"] in ANODIC else []
    )
    galv = max(abs(i - fr) for i in idx if not math.isnan(i) for fr in FRAME_RAIL)
    add = float(part["thickness_added_mm"])
    grip_ok = (
        float(rivet["grip_min_mm"]) <= E2_GRIP[0] + add
        and float(rivet["grip_max_mm"]) >= E2_GRIP[1] + add
    )
    fits = body <= E2_BODY_MAX and grip_ok and float(rivet["blind_d_mm"]) <= E2_BLIND_D
    codes = int(rivet["grip_codes_e2"])
    fit_s = ("yes" if fits else "no") + (f" ({codes} grips)" if codes > 1 and fits else "")
    return Pair(rivet, part, price, margins, t_r, t_c, t_star(price), hold, pub,
                int(part["points_a_face"]) >= BOND_POINTS, cap, galv, fit_s)  # fmt: skip


def pairs() -> list[Pair]:
    return [evaluate(r, p) for r in RIVETS for p in PARTS]


# --- report ---


def yn(ok: bool) -> str:
    return "yes" if ok else "no"


def report() -> str:
    ps = pairs()
    lines = ["Rivets (rivets.csv): price at 60,000 a year from published packs at cost.py's slopes"]
    lines.append(f"{'rivet':<9}{'hole mm':>12}{'grip mm':>12}{'blind d':>8}{'tens kN':>8}"
                 f"{'pub kN':>7}{'USD@60k':>9}{'slot share':>11}{'7.0 in range':>13}")  # fmt: skip
    for r in RIVETS:
        pub = r["pullout_kn"] or "-"
        lines.append(
            f"{r['id']:<9}{r['hole_min_mm'] + '-' + r['hole_max_mm']:>12}"
            f"{r['grip_min_mm'] + '-' + r['grip_max_mm']:>12}{float(r['blind_d_mm']):>8.1f}"
            f"{float(r['tensile_min_kn']):>8.2f}{pub:>7}{rivet_price(r['price_group']):>9.3f}"
            f"{slot_fraction(float(r['blind_d_mm'])):>11.2f}"
            f"{yn(float(r['hole_max_mm']) >= SLOT_W):>13}"
        )
    lines += ["", "Added parts (parts.csv): price at 60,000 a year"]
    for part in PARTS:
        lines.append(f"{part['id']:<9}{part_price(part['price_group']):>7.3f}  {part['name']}")

    lines += ["", "Largest part price P that still saves, USD, central (cost.py)"]
    lines.append(f"{'':<12}" + "".join(f"{m + ' ' + f'{t:g}s ' + b:>16}"
                 for m in ("robot", "crew") for t in T_SCREEN for b in ("1M", "60k")))  # fmt: skip
    lines.append(f"{'P max':<12}" + "".join(f"{p_max(m, t, b):>16.3f}"
                 for m in ("robot", "crew") for t in T_SCREEN for b in ("1M", "60k")))  # fmt: skip

    lines += ["", "Price: margin = P max - pair price, USD (lockbolt at 1M / at 60k)"]
    lines.append(f"{'pair':<18}{'price':>7}{'Tr s':>6}{'Tc s':>6}"
                 + "".join(f"{m[0] + f'{t:g}s ' + b:>9}" for m in ("robot", "crew")
                           for t in T_SCREEN for b in ("1M", "60k"))
                 + f"{'T* s':>7}")  # fmt: skip
    for p in ps:
        vals = [
            p.margins[(m, t, b)] for m in ("robot", "crew") for t in T_SCREEN for b in ("1M", "60k")
        ]
        lines.append(f"{p.name:<18}{p.price:>7.3f}{p.t_robot:>6.1f}{p.t_crew:>6.1f}"
                     + "".join(f"{v:>+9.3f}" for v in vals) + f"{p.t_star:>7.1f}")  # fmt: skip

    lines += [
        "",
        "Gates: price (robot at its set time, lockbolt at 1M), holding margin against 1,621 N",
        "(closed form, flange 1.5 / 2.0 mm; published pull-out), bonding,",
        "capture (lateral / along mm),",
        "galvanic (V), fit to E2",
    ]
    lines.append(f"{'pair':<18}{'price':>8}{'hold 1.5':>9}{'hold 2.0':>9}{'hold pub':>9}{'bond':>6}"
                 f"{'capture':>11}{'galv':>6}{'fit':>14}{'all':>5}")  # fmt: skip
    for p in ps:
        lines.append(
            f"{p.name:<18}{p.margins[('robot', p.t_robot, '1M')]:>+8.3f}"
            f"{p.hold_cf[1.5]:>9.2f}{p.hold_cf[2.0]:>9.2f}{p.hold_pub:>9.2f}{yn(p.bond):>6}"
            f"{p.capture[0]:>6.1f}/{p.capture[1]:<4.1f}{p.galvanic:>6.2f}{p.fit:>14}{yn(p.all_ok):>5}"
        )

    n_ok = sum(p.all_ok for p in ps)
    lines += ["", f"Pairs passing every gate: {n_ok} of {len(ps)}"]
    for gate in ps[0].gates():
        lines.append(f"  pass {gate:<9}{sum(p.gates()[gate] for p in ps):>3}")
    lines += ["", "Bounds"]
    for where, on_plate in (("on the aluminium flange", False), ("on a steel plate", True)):
        best = max(p.hold_pub for p in ps if (float(p.part["blind_bearing_w_mm"]) > 0) == on_plate)
        lines.append(
            f"best published holding margin {where}: {best:.2f} at 1,621 N; "
            f"{best * F_UPLIFT / F_UPLIFT_400:.2f} at the 400 mm span (1,216 N)"
        )
    lines.append(
        f"blind-side bearing needed over the slot, closed form, 1.5 mm: "
        f"{d_needed(1.5):.1f} mm (circle); lateral capture of any pair {ps[0].capture[0]:.1f} "
        f"of {CAPTURE[0]} mm"
    )
    cheapest_bond = min((p for p in ps if p.bond), key=lambda p: p.price)
    lines.append(
        f"cheapest bonding pair {cheapest_bond.name}: {cheapest_bond.price:.3f} USD, "
        f"saves by robot up to T = {cheapest_bond.t_star:.1f} s;"
        f" by crew at T = {cheapest_bond.t_crew:g} s it needs "
        f"{volume_for_crew(cheapest_bond):,.0f} a year"
    )
    holding_bond = min((p for p in ps if p.bond and p.hold_cf[1.5] >= 1), key=lambda p: p.price)
    lines.append(
        f"cheapest pair holding by closed form and bonding {holding_bond.name}: "
        f"{holding_bond.price:.3f} USD, saves by robot up to T = {holding_bond.t_star:.1f} s; "
        f"meets robot T = {holding_bond.t_robot:g} s at "
        f"{volume_for_robot(holding_bond):,.0f} a year"
    )
    return "\n".join(lines) + "\n"


def d_needed(t: float) -> float:
    """Smallest blind-side bearing diameter (mm) whose closed-form pull-over reaches F_UPLIFT."""
    d = SLOT_W
    while pull_over(d, t) < F_UPLIFT:
        d += 0.1
    return d


def _volume(p: Pair, limit: float) -> float:
    """Fasteners a year at which the pair's price (rivet and part at that volume) meets limit."""

    def price(q: float) -> float:
        return rivet_price(p.rivet["price_group"], q) + part_price(p.part["price_group"], q)

    q = float(Q)
    while price(q) > limit and q < 1e10:
        q *= 1.05
    return q


def volume_for_crew(p: Pair) -> float:
    return _volume(p, p_max("crew", p.t_crew, "1M"))


def volume_for_robot(p: Pair) -> float:
    return _volume(p, p_max("robot", p.t_robot, "1M"))


COST_PRICES = COST.load_prices(os.path.join(HERE, "..", "cost", "prices.csv"))
COST_INP = COST.load_inputs(os.path.join(HERE, "..", "cost", "inputs.csv"))
BE = COST.BreakEven()
RIVETS = read("rivets.csv")
PARTS = read("parts.csv")
PART_PRICES = read("prices.csv")
PULLOUT = read("pullout.csv")


def main() -> int:
    sys.stdout.write(report())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
