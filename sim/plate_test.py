"""Landing-check tests: the closed-form plate case, the flow-curve fit and the mesher."""

from __future__ import annotations

import math
import os

from sim import ccx, plate
from sim.materials import AL6063_T6, ETA_SHEET_A
from sim.mesh import Mesh2, graded


def test_plate_matches_closed_form() -> None:
    c = plate.check()
    print(f"plate centre deflection {c.fe_mm:.7f} mm (Mindlin {c.mindlin_mm:.7f}): {c.diff:+.4%}")
    assert abs(c.diff) < 0.01, c  # CAX8R against Mindlin plate theory: -0.26 % at commit
    assert abs(c.reaction_n / plate.Plate().load - 1) < 1e-3, c


def test_voce_fit_hits_tensile_strength_at_necking() -> None:
    for m in (AL6063_T6, ETA_SHEET_A):
        s = m.stress(m.eu)
        assert math.isclose(s * math.exp(-m.eu), m.rm, rel_tol=1e-6)
        h = (m.stress(m.eu + 1e-6) - m.stress(m.eu - 1e-6)) / 2e-6
        assert math.isclose(h, s, rel_tol=1e-3)  # Considere: necking at eu


def test_mesh_merges_shared_nodes_and_orients_quads() -> None:
    m = Mesh2(order=2)
    m.block(lambda s, t: (s, t), graded(2), graded(1), "A")
    m.block(lambda s, t: (1 + s, t), graded(2), graded(1), "A")
    assert len(m.nodes) == 23  # 4 x 1 quad8 elements: 10 corners, 8 + 5 midsides, shared merged
    m.block(lambda s, t: (2 + t, s), graded(1), graded(1), "B")  # a clockwise mapping
    for e in m.elems:
        xy = [m.nodes[n - 1] for n in e[:4]]
        area = sum(xy[k][0] * xy[(k + 1) % 4][1] - xy[(k + 1) % 4][0] * xy[k][1] for k in range(4))
        assert area > 0


def test_default_solver_is_pastix() -> None:
    """With no CCX_* variable the plate (and every case) runs the PaStiX build, 1 thread."""
    keys = ("CCX_THREADS", "CCX_PASTIX", "CCX_SOLVER", "CCX_FAST")
    saved = {k: os.environ.pop(k) for k in keys if k in os.environ}
    try:
        assert ccx.ccx_path() == ccx.CCX_PASTIX
        assert "*STATIC,SOLVER=PASTIX\n" in ccx.deck_for_solver(plate.deck(plate.Plate()))
        assert ccx.solver_env()["CCX_NPROC_EQUATION_SOLVER"] == "1"
        res = ccx.run(plate.deck(plate.Plate()), "plate")
        print(f"plate solver log mentions PaStiX: {'pastix' in res.log.lower()}")
        assert "pastix" in res.log.lower()
        os.environ["CCX_SOLVER"] = "spooles"
        assert "SOLVER=PASTIX" not in ccx.deck_for_solver(plate.deck(plate.Plate()))
    finally:
        os.environ.pop("CCX_SOLVER", None)
        os.environ.update(saved)
