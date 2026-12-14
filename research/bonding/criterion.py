"""Closed forms behind the bonding criterion of research/bonding/README.md (ours, not a simulation).

Run `python research/bonding/criterion.py` to print the worked figures the README quotes.
Every input constant below is published (source id from sources.csv) or ours (marked).
"""

import math

# Resistivities, ohm metre.
RHO_AL_6063 = 3.3e-8  # ~53 % IACS (S06 gives 53-62 % IACS for aluminium alloys)
RHO_SS_304 = 7.2e-7  # ours: handbook value for 304 stainless, not read from a source this run
RHO_STEEL = 1.6e-7  # ours: handbook value for plain carbon steel, not read from a source this run

# Meyer hardness (pressure under a plastic indenter), pascal. HB (kgf/mm2) x 9.81e6.
H_6063_T5 = 60 * 9.81e6  # HB 60 (S12)
H_6005_T5 = 90 * 9.81e6  # HB 90 (S12)
H_ANODIC = 4.0e9  # ours: ~400 HV assumed for a sealed sulfuric (Type II) coating; no source read

VICKERS_AREA = 24.5  # projected area / depth^2 of a 136 deg square pyramid (standard geometry)
VICKERS_FLANK = 26.43  # flank (surface) area / depth^2 of the same pyramid


def constriction_resistance(rho_1: float, rho_2: float, radius: float) -> float:
    """Holm constriction resistance of one circular a-spot of `radius` m between two half-spaces."""
    return (rho_1 + rho_2) / (4.0 * radius)


def plastic_spot_radius(force: float, hardness: float) -> float:
    """Radius (m) of a fully plastic contact carrying `force` N on metal of Meyer `hardness` Pa."""
    return math.sqrt(force / (math.pi * hardness))


def pyramid_force(depth: float, coating: float, h_metal: float, h_coating: float) -> float:
    """Force (N) to push a sharp 136 deg pyramid to `depth` m through a `coating` m thick film.

    Upper-bound sum: the coating's hardness acts on the projected area at the coating depth, the
    metal's on the remaining projected area. Ignores friction and pile-up (closed form, ours).
    """
    in_coating = min(depth, coating)
    a_coat = VICKERS_AREA * in_coating**2
    a_total = VICKERS_AREA * depth**2
    return h_coating * a_coat + h_metal * (a_total - a_coat)


def embedded_point_resistance(depth: float, coating: float, rho_tooth: float) -> float:
    """Resistance (ohm) of one pyramid tooth whose flanks touch bare metal below the coating.

    The flank area below the coating is taken as one equivalent circular spot (ours).
    """
    area = VICKERS_FLANK * (depth**2 - coating**2)
    if area <= 0.0:
        return math.inf
    return constriction_resistance(RHO_AL_6063, rho_tooth, math.sqrt(area / math.pi))


def main() -> None:
    coating = 25e-6  # thickest frame anodising found (S10, S11: 18-25 um classes)
    depth = 50e-6  # criterion: coating + 25 um into the metal (ours)
    for name, h in (("6063-T5", H_6063_T5), ("6005-T5", H_6005_T5)):
        f = pyramid_force(depth, coating, h, H_ANODIC)
        print(f"force per point to {depth * 1e6:.0f} um through 25 um, {name}: {f:.0f} N")
    r_ss = embedded_point_resistance(depth, coating, RHO_SS_304)
    r_st = embedded_point_resistance(depth, coating, RHO_STEEL)
    print(f"one embedded point: stainless tooth {r_ss * 1e3:.2f} mohm, steel {r_st * 1e3:.2f} mohm")
    print(f"four points in parallel, stainless: {r_ss / 4 * 1e3:.2f} mohm")
    a = plastic_spot_radius(100.0, H_6063_T5)
    r = constriction_resistance(RHO_AL_6063, RHO_AL_6063, a)
    print(f"100 N plastic Al-Al spot: radius {a * 1e6:.0f} um, {r * 1e6:.0f} uohm")


if __name__ == "__main__":
    main()
