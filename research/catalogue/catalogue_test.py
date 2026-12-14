"""Tests for catalogue.py: closed forms against hand cases, data complete, README is the output."""

import math
import os
import re

from research.catalogue import catalogue as cat

HERE = os.path.dirname(os.path.abspath(__file__))


def test_slot_fraction_limits() -> None:
    assert cat.slot_fraction(cat.SLOT_W) == 0.0  # a 7 mm circle sits inside the slot
    assert cat.slot_fraction(cat.SLOT_L + 0.2) == 1.0  # past the slot's ends all of it bears


def test_pull_over_matches_adm_form_for_a_full_bearing() -> None:
    # 16 mm washer (E2) on a 1.5 mm flange: t D Ftu
    assert math.isclose(cat.pull_over(16.0, 1.5), 1.5 * 16.0 * cat.FTU_6063_T5)


def test_plate_bending_hand_case() -> None:
    # 16 x 2.0 S355 plate over the 10 mm slot: Mp = 16*4*355/4 = 5680 N mm vs 1621*10/4
    assert math.isclose(cat.plate_bending(16.0, 2.0, 355.0), 5680 / (1621 * 10 / 4))


def test_rivet_price_at_anchor_is_cost_py_reference() -> None:
    assert math.isclose(
        cat.rivet_price("maglok_al"), cat.COST.rivet_price(cat.COST_PRICES, cat.Q), rel_tol=1e-12
    )


def test_every_rivet_and_part_is_complete() -> None:
    for r in cat.RIVETS:
        for k in ("hole_max_mm", "grip_min_mm", "grip_max_mm", "blind_d_mm", "tensile_min_kn"):
            assert float(r[k]) > 0, (r["id"], k)
        assert r["strength_source"] and r["price_basis"] and r["blind_d_basis"]
        assert r["galvanic"] in cat.ANODIC
    for p in cat.PARTS:
        assert p["basis"] and p["price_basis"]


def test_no_stainless_on_zinc() -> None:
    assert abs(cat.ANODIC["stainless"] - cat.FRAME_RAIL[1]) > cat.GALVANIC_LIMIT


def test_readme_matches_output() -> None:
    with open(os.path.join(HERE, "README.md")) as f:
        readme = f.read()
    block = re.search(r"```\n(Rivets \(rivets\.csv\).*?)\n```", readme, re.S)
    assert block is not None
    assert block.group(1) + "\n" == cat.report()
