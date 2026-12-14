"""Tests of the tooth model's geometry, read-back and bond arithmetic, and its Meyer/Tabor check."""

from __future__ import annotations

import math
from dataclasses import replace

import pytest

from research.bonding import criterion as cr
from sim import bond, tooth
from sim.materials import AL6063_T5


def test_vickers_equivalent_cone_has_vickers_projected_area() -> None:
    assert math.isclose(math.pi * math.tan(math.radians(70.3)) ** 2, cr.VICKERS_AREA, rel_tol=2e-3)


def test_profile_is_round_at_the_tip_and_straight_on_the_flank() -> None:
    c = tooth.Case(tip_r=0.005, half_angle=45.0)
    assert tooth.profile(c, 0.0) == 0.0
    slope = (tooth.profile(c, 0.1) - tooth.profile(c, 0.05)) / 0.05
    assert math.isclose(slope, 1.0, rel_tol=1e-9)


def test_principal_strain_takes_the_hoop_term_when_larger() -> None:
    assert math.isclose(tooth.principal(0.001, -0.001, 0.0, 0.0), 0.001)
    assert math.isclose(tooth.principal(0.0, 0.0, 0.004, 0.0), 0.004)
    assert math.isclose(tooth.principal(0.0, 0.0, 0.0, 0.002), 0.002)


def test_parse_groups_blocks_by_time() -> None:
    dat = """
 total force (fx,fy,fz) for set DRIVE and time  0.5000000E+00

       1.0 -2.0  0.0

 displacements (vx,vy,vz) for set PSURF and time  0.5000000E+00

         7  1.0E-03 -2.0E-03  0.0
"""
    blocks = tooth.parse(dat)
    assert len(blocks) == 1
    t, b = blocks[0]
    assert t == 0.5 and b["force:DRIVE"] == [[1.0, -2.0, 0.0]]
    assert b["displacements:PSURF"][0][0] == 7


def test_bond_reproduces_criterion_closed_form_on_the_vickers_flank() -> None:
    a = cr.VICKERS_FLANK * (50e-6**2 - 25e-6**2)
    r = bond.tooth_resistance(a, cr.RHO_SS_304)
    assert math.isclose(r, cr.embedded_point_resistance(50e-6, 25e-6, cr.RHO_SS_304))
    assert math.isinf(bond.tooth_resistance(0.0, cr.RHO_SS_304))


def test_fewest_teeth_meets_target_and_one_fewer_does_not() -> None:
    r1 = 1.5e-3
    n = bond.fewest_teeth(r1, cr.RHO_SS_304)
    assert bond.face_resistance(r1, n, cr.RHO_SS_304) <= bond.TARGET_OHM
    assert bond.face_resistance(r1, n - 1, cr.RHO_SS_304) > bond.TARGET_OHM


# The closed-form case: a rigid Vickers-equivalent cone into uncoated 6063-T5, coarse mesh, against
# Meyer/Tabor with the model's own flow curve (H = 3 sigma at 8 % strain). Full mesh in README.
def test_rigid_cone_into_bare_6063_matches_tabor() -> None:
    c = replace(tooth.Case(name="tabor"), oxide=None, travel=0.05, h=0.02, fine=0.25, max_inc=0.05)
    o = tooth.solve(c)
    h_tabor = 3 * AL6063_T5.stress(0.08)
    d = o.depth_mm[-1]
    closed = h_tabor * cr.VICKERS_AREA * d**2
    assert abs(o.f_n[-1] / closed - 1) < 0.20, (o.f_n[-1], closed)


@pytest.mark.slow
def test_coated_cone_cracks_the_layer_before_the_tip_reaches_the_metal() -> None:
    c = replace(tooth.Case(name="crk"), tooth=tooth.STAINLESS, travel=0.03, h=0.008)
    o = tooth.solve(c)
    assert o.crack_depth_mm < c.ox_t
