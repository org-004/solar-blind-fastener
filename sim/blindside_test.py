"""Blind-side footprints and decks (fast), and one short coarse solve (slow)."""

from __future__ import annotations

import math
from dataclasses import replace

import pytest

from sim import blindside
from sim.blindside import Blind


def test_footprints() -> None:
    r = Blind(shape="round", reach=6.0)
    assert r.footprint(0.3) == pytest.approx(6.0)
    bar = Blind(shape="bar", reach=8.0, arm_w=6.0, angle=90.0)
    assert bar.footprint(math.pi / 2) == pytest.approx(8.0)  # along the bar
    assert bar.footprint(0.0) == pytest.approx(3.3 + 0.5)  # across it: the collar
    legs = Blind(shape="legs", n_legs=3, reach=8.0, arm_w=4.0, angle=90.0)
    assert legs.footprint(math.radians(210)) == pytest.approx(8.0)
    assert legs.footprint(math.radians(30)) == pytest.approx(3.8)


def test_bearing_area_of_round_bulb() -> None:
    out, tot = blindside.bearing_area(Blind(shape="round", reach=6.0), n=300)
    assert tot == pytest.approx(math.pi * 36, rel=0.01)
    slot = 3 * 7 + math.pi * 3.5**2  # the 10 x 7 obround
    assert out == pytest.approx(tot - slot, rel=0.02)


def test_decks_build() -> None:
    for b in (
        Blind(shape="legs", n_legs=3, reach=8.0, arm_w=4.0),
        Blind(shape="round", reach=6.0, offset=1.5, cycle_u=(1.0,)),
    ):
        text = blindside.deck(b).deck
        assert "*CONTACT PAIR" in text
        assert text.count("*STEP") == (2 if b.cycle_u else 1)
        assert ("SYM,1,1" in text) != b.full


@pytest.mark.slow
def test_coarse_round_bulb_carries_load() -> None:
    b = Blind(name="tq", reach=6.0, n_side=4, n_rad=6, n_ang=3, travel=0.4, max_inc=0.25)
    o = blindside.solve(b)
    assert o.u_mm[-1] == pytest.approx(0.4)
    assert 300 < o.f_n[-1] < 3000


def test_wall_model_decks() -> None:
    """Run 721: the frame wall on the flange's outer strip, clamped or pinned at its top."""
    base = Blind(shape="round", reach=8.4, length=60.0, n_far=4)
    rigid = blindside.deck(base)
    for top in ("clamped", "pinned"):
        b = Blind(shape="round", reach=8.4, length=60.0, n_far=4, wall_h=23.0, wall_top=top)
        bt = blindside.deck(b)
        zs = [z for _, _, z in bt.mesh.nodes]
        assert max(zs) == pytest.approx(1.7 + 23.0)
        assert len(bt.mesh.elems) > len(rigid.mesh.elems)
        held = blindside.wall_nodes(b, bt.mesh)
        assert all(bt.mesh.nodes[i - 1][2] == pytest.approx(24.7) for i in held)
        ys = {round(bt.mesh.nodes[i - 1][1], 6) for i in held}
        assert len(ys) == (1 if top == "pinned" else 5)


def test_reach_across_and_extent() -> None:
    c = Blind(shape="legs", n_legs=4, arm_w=4.5, angle=0.0, reach=12.0, reach_y=11.0)
    rx, ry = c.extent()
    assert rx == pytest.approx(12.0, abs=0.01)
    assert ry == pytest.approx(11.0, abs=0.01)
    blindside.deck(replace(c, length=60.0, n_far=4))  # a footprint longer than the square
