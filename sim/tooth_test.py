"""Tests of the tooth model's geometry, read-back and bond arithmetic, and its Meyer/Tabor check."""

from __future__ import annotations

import math
from dataclasses import replace

import pytest

from research.bonding import criterion as cr
from sim import bond, tooth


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


# The closed-form case. The FE run takes over a minute even coarse (64-110 s here), so it is slow;
# the landing check holds the recorded full-mesh results (sim/results/tooth_*.json) instead.
def test_recorded_meyer_case_matches_tabor_pressure_and_meyer_force() -> None:
    m = bond.load("meyer")["pyramid_rigid_uncoated"]
    x = bond.meyer(m, 0.050)
    assert abs(x["p_h"] - 1) < 0.05, x  # mean contact pressure vs Tabor: -1.4 % at commit
    assert 0.0 < x["f"] / x["f_hb"] - 1 < 0.20, x  # pile-up adds area: +11.6 % at commit


def test_recorded_ball_case_matches_the_published_impression() -> None:
    from sim.tooth_cases import BALL_TEST

    x = bond.ball(bond.load("ball")["ball_load"], BALL_TEST["load_n"])
    assert abs(x["residual_depth"] * 1e3 / BALL_TEST["depth_um"] - 1) < 0.05, x
    assert abs(x["diameter"] * 1e3 / BALL_TEST["width_um"] - 1) < 0.05, x
    assert x["crack_f"] < BALL_TEST["load_n"]  # published: layer cracked and fragmented


def test_recorded_teeth_meet_one_mohm_with_four_teeth_at_50_um() -> None:
    for k, r in bond.load("teeth").items():
        x = bond.design(r, 0.050)
        assert x["n"] == bond.MIN_POINTS and x["r_face_mohm"] <= 1.0, (k, x)
        assert r["crack_depth_mm"] < 0.050, k


@pytest.mark.slow
def test_rigid_cone_into_bare_6063_matches_tabor() -> None:
    c = replace(
        tooth.Case(name="tabor"),
        oxide=None,
        travel=0.04,
        h=0.02,
        fine=0.2,
        width=0.8,
        sub_t=0.8,
        max_inc=0.1,
        tooth_w=0.2,
        tooth_h=0.1,
        contact="NODE TO SURFACE",  # surface-to-surface stops early on this coarse mesh
    )
    o = tooth.solve(c)
    d, a = o.depth_mm[-1], o.contact_r_mm[-1]
    h = bond.h_tabor()
    assert abs(o.f_n[-1] / (math.pi * a**2) / h - 1) < 0.10  # +7 % at commit (coarse mesh)
    assert abs(o.f_n[-1] / (h * cr.VICKERS_AREA * d**2) - 1.17) < 0.05
