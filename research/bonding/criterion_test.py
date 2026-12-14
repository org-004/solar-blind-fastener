"""Checks the closed forms in criterion.py and the figures research/bonding/README.md quotes."""

import math

from research.bonding import criterion as c


def test_holm_spot_matches_hand_value() -> None:
    # Two aluminium half-spaces, 0.1 mm spot: rho / (2 a).
    r = c.constriction_resistance(c.RHO_AL_6063, c.RHO_AL_6063, 1e-4)
    assert math.isclose(r, c.RHO_AL_6063 / 2e-4)


def test_plastic_spot_carries_its_force() -> None:
    a = c.plastic_spot_radius(100.0, c.H_6063_T5)
    assert math.isclose(math.pi * a**2 * c.H_6063_T5, 100.0)


def test_pyramid_force_reduces_to_meyer_without_coating() -> None:
    f = c.pyramid_force(50e-6, 0.0, c.H_6063_T5, c.H_ANODIC)
    assert math.isclose(f, c.H_6063_T5 * c.VICKERS_AREA * (50e-6) ** 2)


def test_readme_criterion_figures() -> None:
    f_6063 = c.pyramid_force(50e-6, 25e-6, c.H_6063_T5, c.H_ANODIC)
    f_6005 = c.pyramid_force(50e-6, 25e-6, c.H_6005_T5, c.H_ANODIC)
    assert 85 < f_6063 < 90
    assert 100 < f_6005 < 105
    assert 1.45 * f_6005 < 150  # the 150 N a point criterion keeps >= 1.45 x on 6005-T5
    r_point = c.embedded_point_resistance(50e-6, 25e-6, c.RHO_SS_304)
    assert 1.4e-3 < r_point < 1.6e-3
    assert 0.35e-3 < r_point / 4 < 0.40e-3  # four points: WEEB measured 0.43-0.59 mohm (S08)


def test_tooth_that_stops_in_the_coating_does_not_conduct() -> None:
    assert math.isinf(c.embedded_point_resistance(20e-6, 25e-6, c.RHO_SS_304))
