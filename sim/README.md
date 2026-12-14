# sim: finite-element method for setting and pulling out the blind fastener

Every figure on this page is **simulated** (CalculiX 2.22, at the commit that lands this page,
with the command given) unless marked **published** (with source and test condition) or **ours**
(an assumption, with its basis). Nothing here is a test result and nothing claims compliance.

## Run it

| What | Command | Wall | Peak memory |
|---|---|---|---|
| Build the pinned solver (CalculiX 2.22 + SPOOLES 2.2, sha256-checked sources; ARPACK, OpenBLAS and the Fortran runtime linked statically) into `.tools/ccx` | `sim/install_ccx.sh` (the landing check runs it; needs `gfortran libarpack2-dev libopenblas-dev`, installed by apt if missing; CI caches `.tools/ccx`) | 53-64 s once on 8 cores (136 s CPU, 17 MB kept), then 0 s | — |
| Closed-form check (R2), in the landing check | `.venv/bin/python -m sim.plate` | 0.05 s | < 20 MiB |
| Published-test check (R3), 10 axisymmetric cases | `.venv/bin/python -m sim.cases r3` | 198 s (5 parallel) | 52 MiB a case |
| Round hole, axisymmetric (R4) | `.venv/bin/python -m sim.cases r4` | 74 s (5 parallel) | 34 MiB a case |
| Sensitivities (R5) | `.venv/bin/python -m sim.cases sens` | 235 s (5 parallel) | 56 MiB a case |
| Flange 3D, surface-to-surface contact (R4 table): round and slot, 8 / 10 / 13 mm | `.venv/bin/python -m sim.cases d8 --jobs 2`, `... s2s --jobs 2`, `... slot_alt --jobs 3` | 29-45 min a case | 0.5-1.6 GiB a case |
| Flange 3D, node-to-surface (first runs, kept for the record) | `.venv/bin/python -m sim.cases flange --jobs 3` | 18-20 min a case | 1.3-2.1 GiB a case |
| 3D against axisymmetric (every edge clamped on a 28 mm square) | `.venv/bin/python -m sim.cases square --jobs 1` (opt-in `CCX_FAST=2`: 1.39x, see "Threads and build flags") | 23 min | 1.4 GiB |
| One case by hand | `.venv/bin/python -m sim.pullthrough --help`, `.venv/bin/python -m sim.flange --help` | | |
| Slow test (R3 at 0.7 mm) | `.venv/bin/python -m pytest -m slow sim` | ~65 s | |

Results, with the full force-travel curves, are in `sim/results/<group>.json`. Decks are in mm, N,
MPa. gmsh has no aarch64 wheel and Debian 13 has no CalculiX package, so meshes are mapped by
`sim/mesh.py` and the solver is built from source.

## Pinning and threads (run 701)

The solver binary depends on no apt package at run time except `libgomp1` (it ships with `gcc`):
ARPACK, OpenBLAS and the Fortran runtime are linked in statically. Apt is needed only to build it.
`sim/install_ccx.sh` writes the versions it built with to `.tools/ccx/BUILT_WITH` and prints them.

| Used by | OS | gcc / gfortran | libarpack2-dev | libopenblas-dev |
|---|---|---|---|---|
| Engineers' containers (aarch64) | Debian 13 | 4:14.2.0-1 | 3.9.1-6 | 0.3.29+ds-3 |
| CI (x86_64, `ubuntu-latest`) | Ubuntu 26.04 | 4:15.2.0-5ubuntu1 | 3.9.1-6build1 | 0.3.32+ds-5 |

The versions are listed, not pinned: Debian and Ubuntu archives carry one version per release, and
CI's image moves on its own. The sources (CalculiX, SPOOLES) are sha256-pinned, so a different
ARPACK or OpenBLAS changes only rounding. The plate case's centre deflection printed by
`tools/check.sh` (`pytest -rA`) is **0.0908879 mm on both**, i.e. identical to 7 digits
(Debian aarch64 and Ubuntu x86_64 CI, difference 0.0000000 mm); a drift in ARPACK or OpenBLAS shows as a change
in the 5th digit or later, and the test fails only if the difference to Mindlin leaves 1 % (now -0.26 %).

### Threads and build flags (runs 701, 718): opt-in `CCX_FAST`, default unchanged

Opt-in: `sim/install_ccx.sh fast` builds `.tools/ccx-fast` (same sources; SPOOLES at `-O3` instead
of the stock `-O`, and SPOOLES' multi-threaded factor and solve, `-DUSE_MT=1`, **no OpenMP**).
`CCX_FAST=2 .venv/bin/python -m sim.cases square` (any 3D case) then runs it with 2 solver threads;
unset, nothing changes. Measured on the full `square` case, **1.39x faster in wall time (1450 s to
1044 s), the same peak force (3754.6 N) and travel (2.842 mm) as `results/square.json`**, plate check
-0.26 % with it set. Measured on a host with load average 8-12 on 8 cores, i.e. ~0 idle cores: the
2nd thread competed for a core, so on an idle machine the gain should be at least this. Use 2 threads:
4 was slower than 2 here (below).

All runs one at a time, 1 CPU-thread unless stated, `OMP_NUM_THREADS=1` and `OPENBLAS_NUM_THREADS=1`,
`nproc` 8, load average in `results/threads.json`. "Short" is `square` cut to 1 mm of travel at the
same 0.1 mm increments (22 increments, 111 iterations, 2 unconverged attempts, 508 contact springs);
`python -m sim.probe_threads --travel 1.0 --solver .tools/ccx-fast --nproc 2` reproduces a row.

| Build, solver threads | Short wall | Short CPU | Full wall | Full CPU | Peak memory (full) | Peak force | Travel | vs `square.json` |
|---|---|---|---|---|---|---|---|---|
| default (`-O`, SPOOLES serial), 1 | 353 s | 341 s | 1450 s | 1383 s | 1443 MiB | 3754.6 N | 2.842 mm | 0 / 0 |
| SPOOLES `-O3`, 1 | 299 s (1.18x) | 284 s | 1182 s (1.23x) | 1124 s | 1474 MiB | 3754.6 N | 2.842 mm | 0 / 0 |
| SPOOLES-MT `-O`, 2 | 304 s (1.16x) | 412 s | not run | | | 2147.7 N* | | |
| SPOOLES-MT `-O`, 4 | 292 s (1.21x) | 529 s | not run | | | 2147.7 N* | | |
| **SPOOLES-MT `-O3`, 2 (`CCX_FAST=2`)** | **233 s (1.51x)** | 276 s | **1044 s (1.39x)** | 1286 s | 1109 MiB | 3754.6 N | 2.842 mm | 0 / 0 |
| SPOOLES-MT `-O3`, 4 | 255 s (1.38x) | 401 s | not run | | | 2147.7 N* | | |
| run 701: SPOOLES-MT **+ OpenMP**, 4 | | | 3400 s (own host load) | 6686 s | 1155 MiB | 3434.4 N (-8.5 %) | 2.362 mm | -8.5 % / -17 % |

\* Short case: the same 2147.7 N at 1.0 mm in every build (the peak of a 1 mm run is its last point).

The full case stops at 2.84 mm ("solver stopped", `solver_complete: false` in `results/square.json`)
single-threaded too: it is the case's own convergence limit (13 unconverged attempts, 74 increments,
462-464 iterations in every build), not something threads cause. Every build without OpenMP follows
the same increments and stops at the same place; 701's 4-thread run, built with OpenMP, did not, so
its shorter travel came from OpenMP (assembly changes in the last digits and the contact path
changes), not from SPOOLES-MT. Its slowness was OpenMP contention on a shared host.

Where the time goes (R1; `gperftools` on the short single-thread default run, 340 s CPU, 34,000
samples): **85 % in SPOOLES** (84 % factorising, <1 % back-substitution), 10 % assembling the stiffness
(`mafillsm`: C3D20R elements 7 %, material routine 4 %), the rest contact search, output and set-up.
Within factorising: the dense update kernels `DVdot33`/`DVaxpy` (no BLAS in SPOOLES) 45 %, sorting
the sparse matrix 12 %, ordering 6 %. A 3D case is 30,376 equations; **every iteration refactorises
the matrix at about 3.1 s** (1450 s / 462 iterations in full, 353 s / 111 in short).

Advice for the case models (R4, not applied): wall time is iterations x ~3.1 s, so the levers are
the number of iterations, not the solve. (1) The step uses 0.1 mm increments (`max_inc` 0.02 of 5 mm) and needs 3-8 iterations each (mean
6.2 over the full run's 74 increments). (2) The 13 unconverged attempts (cutbacks) used 107 of the
462 iterations, **23 % of the wall time**: contact chatter and cutbacks, which a contact setting
that avoids them (penalty, stabilisation) would save, more than any solver flag. (3) Mesh and
increment size were not varied here (not measured; the cost per iteration depends on the equation
count, 30,376, and the iterations on the increment). Compute these from `*.sta` (columns:
increment, attempt, iterations).

## Choice of tool (R1)

| | CalculiX 2.22 (chosen) | Code_Aster 17 | FEniCSx 0.9 | MOOSE | Elmer 9 |
|---|---|---|---|---|---|
| Licence | GPL-2 | GPL-3 | LGPL-3 | LGPL-2.1 | GPL-2 / LGPL-2.1 |
| Large-strain elasto-plasticity | yes (NLGEOM, isotropic/kinematic hardening, built in) | yes (SIMO_MIEHE, GDEF_LOG) | write it yourself (return mapping in UFL) | yes (finite-strain plasticity in solid mechanics module) | small-strain plasticity only, limited |
| Contact with friction | yes: node-to-surface and surface-to-surface penalty, Coulomb | yes: continuous (augmented Lagrangian) and discrete | none built in (penalty / Nitsche by hand) | yes: mortar and node-face | basic, not for large slip |
| Axisymmetric and 3D | both (CAX8R, C3D20R) | both | both (axisymmetric by hand) | both | both |
| Damage / failure | none native beyond user material; fracture-onset by post-processing a strain criterion (used here) | GTN, Rousselier, cohesive zones built in | by hand | damage, XFEM, phase field | none |
| Install on a container (Debian 13 aarch64, no GUI) | not packaged; `sim/install_ccx.sh` builds it in 54 s from pinned sources, one 5.5 MB binary | not packaged in Debian 13; upstream container or source build (not tried) | `apt install python3-dolfinx` 0.9.0 | conda or source build, ~1 h (not tried) | not packaged in Debian 13 (`elmerfem-csc` absent) |
| Inputs | Abaqus-like text deck, easy to generate from Python | `.comm` Python + `.med` mesh (needs a mesher) | Python | input file + C++ | `.sif` + mesh |

CalculiX is chosen: it is the only candidate that has both large-strain plasticity and frictional
contact built in **and** installs in a minute with no GUI and no container, and its Abaqus-like
decks are generated directly by the Python here. Code_Aster is the stronger fallback when ductile
damage (GTN) is needed and a container is acceptable. FEniCSx installs most easily but lacks
contact and plasticity. What CalculiX lacks: a built-in ductile damage model (fracture onset is a
post-processed strain criterion), robust convergence once the sheet slips over the bulb's edge
(runs often stop there: `solver stopped` in the results; in 3D, node-to-surface contact
also gave a spurious jump in hole-edge strain at 2.4 mm that surface-to-surface does not, with the
same forces within 3 %), and threaded solves (opt-in `CCX_FAST`, see "Threads and build flags"; cases still run in parallel instead). The setting of the bulb (forming) is
within its reach (large strain, self-contact) but **was not modelled** here.

## Checks

### Closed form (R2): clamped circular plate, ring load — in `tools/check.sh`

Plate radius 40 mm, 1.7 mm thick, E = 69.5 GPa, nu = 0.33, 100 N spread on the annulus 5-6 mm,
CAX8R 80 x 4. Closed form: ring load on a clamped plate (Timoshenko & Woinowsky-Krieger, 1959,
sec. 19, by reciprocity with the central-load deflection) integrated over the annulus, plus the
Mindlin shear term P ln(a/b) / (2 pi k G t).

| Figure | Value |
|---|---|
| Centre deflection, CalculiX | 0.09089 mm |
| Closed form, Kirchhoff / Mindlin | 0.09027 / 0.09112 mm |
| Difference against Mindlin | **-0.26 %** (test bound 1 %) |
| Clamp reaction against load | 100.00 N of 100 N |

Command: `.venv/bin/python -m sim.plate`; test `sim/plate_test.py::test_plate_matches_closed_form`.
The linear CAX4 element locks on the same case (-5.1 %), so every model here uses quadratic
elements (CAX8R, C3D20R).

### Published test (R3): ETA-13/0255 BULB-TITE 6.3 pull-out from aluminium sheet

**Published:** DIBt ETA-13/0255 of 22 July 2022, Annex 28, blind rivet BT-C ALAL 6,3xL F W
(body EN AW-5056, mandrel EN AW-2017), characteristic pull-out resistance Fo,Rk of the blind head
from component II, aluminium sheet class A (EN 573, Rm >= 165 MPa), drilled hole <= 6.6 mm; read
2026-12-14. Only peak values are published (characteristic, i.e. a lower fractile of tests), no
curves, and no set blind-side diameter (the annex draws the unset rivet).

**Model:** axisymmetric, sheet clamped at r = 20 mm (ours), Voce curve Rp 130 / Rm 165 MPa
(ours, class minimum), hole 6.6 mm, body 6.3 mm, friction 0.2, rigid-like steel bearing disc.
The three-legged Bulb-Tite head is replaced by an axisymmetric disc of **effective bearing
diameter 8 mm**: the one fitted parameter (the better of two trial diameters, 8 and 10 mm,
held for all five thicknesses).

| tII mm | Fo,Rk published kN | model, 8 mm disc kN | diff | model, 10 mm disc kN | diff |
|---|---|---|---|---|---|
| 0.5 | 0.35 | 0.353 plateau; 0.432 last converged | +1 % / +23 % | 0.683 | +95 % |
| 0.7 | 0.61 | 0.658 | +8 % | 0.994 | +63 % |
| 0.8 | 0.73 | 0.765 | +5 % | 1.140 | +56 % |
| 0.9 | 0.87 | 0.891 | +2 % | 1.328 | +53 % |
| 1.0 | 1.02 | 1.026 | +1 % | 1.516 | +49 % |

Command: `.venv/bin/python -m sim.cases r3` (198 s, 52 MiB a case); slow test
`sim/pullthrough_test.py` holds the 0.7 mm case within 10 %. Peaks are the running median of
5 increments (contact chatter); every 8 mm case is limited by the **force maximum** (the bulb
drawing through as the hole edge stretches and dishes), not by edge fracture.

What it shows: with one effective diameter the model follows the published rise with thickness
from 0.5 to 1.0 mm within +1 to +8 % (the 0.5 mm run stops at the force maximum; its plateau is
353 N). Where the curves part cannot be said: no curve is published. At tII >= 1.0 mm the
published value stops rising (1.02 kN for 1.0-2.0 mm, 1.33 kN for class B): the limit there is
the aluminium rivet's own blind head (its nominal tension is 2.50 kN, so not the shank), which
this rigid-bulb model does not represent. **So the published 1.00-1.34 kN plateau the org has
used is the rivet's, not the 1.7 mm flange's.** The check is weaker than a curve match: the 8 mm
is fitted, and a characteristic value is below the test mean, so at the mean the effective
diameter would be somewhat above 8 mm.

## Pull-through from the 1.7 mm 6063-T6 flange (R4) — simulated

Sheet 6063-T6 at EN 755-2 minimum (Rp 170, Rm 215 MPa), hole 6.8 mm (Auto-Bulb ABP-4U8 hole
6.63-6.91, body 6.60 max, head 13.0: **published**, Howmet brochure 2023), friction 0.2, fracture
onset when the hole edge's true tangential strain reaches 0.30 (ours). The bulb's formed
diameter is not published: 10 mm is **ours** (about 1.5 x the body); 8 mm is the R3 effective
value of an aluminium tri-fold bulb; 13 mm is the Auto-Bulb's head, for a joint with the head on
the flange.

| Case (model) | Bearing dia. mm | Peak kN | Limit | vs 1.00-1.34 kN published | vs 1.621 kN needed |
|---|---|---|---|---|---|
| Round hole, axisymmetric, clamped at r = 14 mm | 8 | 2.80 | force maximum | 2.1-2.8 x | 1.73 x |
| Round hole, axisymmetric | 9 | 3.44 | edge fracture | | 2.12 x |
| Round hole, axisymmetric | **10** | **3.99** | edge fracture | 3.0-4.0 x | 2.46 x |
| Round hole, axisymmetric | 11 | 4.61 | edge fracture | | 2.85 x |
| Round hole, axisymmetric (head) | 13 | 6.00 | edge fracture | | 3.70 x |
| Round hole, 3D flange | 8 | >= 1.76 (1.62 reached at 2.73 mm) | solver stopped at 3.1 mm | >= 1.3 x | >= 1.08 x |
| Round hole, 3D flange | **10** | **>= 2.60** (1.62 reached at 2.30 mm) | none within 5 mm travel | >= 1.9 x | >= 1.60 x |
| **10 x 7 slot, 3D flange** | 8 | **0.93** at 1.62 mm | **edge fracture** | 0.69-0.93 x | **0.57 x** |
| **10 x 7 slot, 3D flange** | **10** | **>= 1.66** (1.62 reached at 3.54 mm) | solver stopped at 3.7 mm | >= 1.2 x | >= 1.02 x |
| 10 x 7 slot, 3D flange (head) | 13 | >= 2.73 (1.62 reached at 2.27 mm) | none within 5 mm travel | >= 2.0 x | >= 1.68 x |

Commands: `.venv/bin/python -m sim.cases r4` (axisymmetric, `sim/results/r4.json`); 3D rows from
`sim.cases d8` (8 mm), `s2s` (round 10 mm, slot 13 mm) and `slot_alt` (slot 10 mm, the
surface-to-surface row), all surface-to-surface contact with penalty 2e5 MPa/mm and 1 % steps.
">=" marks a run that ended (end of travel, or the solver stopping) while the force was still
rising and the edge strain was below 0.30: the figure is a lower bound on the peak.

3D model: half of the 28 mm flange (Jinko frame, `parts.md`) about the hole's centre plane,
80 mm long, clamped along the frame wall at 14 mm from the hole, free edge at 14 mm on the other
side, C3D20R, two elements through the thickness; the slot's long axis runs along the frame
(ours). Force at equal travel, 3D, kN:

| Travel mm | Round, 10 mm | Slot, 10 mm | Slot vs round | Round, 8 mm | Slot, 8 mm | Slot vs round |
|---|---|---|---|---|---|---|
| 0.5 | 0.87 | 0.76 | -13 % | 0.79 | 0.62 | -22 % |
| 1.0 | 1.11 | 0.99 | -11 % | 1.02 | 0.82 | -20 % |
| 2.0 | 1.46 | 1.22 | -16 % | 1.29 | 0.96 | -26 % |
| 3.0 | 1.96 | 1.46 | -26 % | 1.72 | (fractured) | |

What the 3D model changes and what the slot changes:
- **The axisymmetric clamp overstates the flange.** With every edge of a 28 mm square clamped,
  the 3D model peaks at 3.75 kN against 3.79-3.99 kN axisymmetric (clamped at 20 or 14 mm): the
  two models agree within 6 %. With the real free edge, the same round hole and 10 mm bulb carry
  1.46 kN at 2 mm travel instead of 3.15 kN: the flange bends as a cantilever from the wall and
  the joint's figure is set by how much travel is allowed, not by a pull-through.
- **The slot matters when the bearing is shorter than the slot.** An 8 mm bearing (what the
  R3 check says a deformable tri-fold bulb acts like) over the 10 x 7 slot bears only on the
  slot's long sides, wedges them apart and reaches edge fracture at 0.93 kN, below the published
  1.00-1.34 kN and the 1.621 kN needed; over a round hole it carries at least 1.76 kN. A 10 mm
  bearing over the slot carries 11-26 % less than over a round hole at the same travel and needs
  3.5 mm of travel to reach 1.621 kN (2.3 mm round). A 13 mm head bears all around the slot and
  is as good as a round hole.
- So for the slot a blind side that bears beyond the slot's 10 mm length is what matters; the
  rivet's own blind head (the ETA plateau), not the 1.7 mm flange, is the published limit.

## Tightest assumptions and how much they move the peak

Round hole, 10 mm bearing, axisymmetric: base 3.99 kN (`sim/results/sens.json`,
`.venv/bin/python -m sim.cases sens`).

| Assumption | Base | Varied | Peak kN | Change |
|---|---|---|---|---|
| Bulb bearing diameter (not published) | 10 mm | 8 / 9 / 11 / 13 mm | 2.80 / 3.44 / 4.61 / 6.00 | -30 / -14 / +16 / +51 % |
| Frame alloy curve | 6063-T6 EN min | 6063-T5 min / 6063-T6 typical / 6005-T6 min | 3.24 / 4.53 / 5.00 | -19 / +14 / +25 % |
| Fracture criterion (edge strain) | 0.30 | 0.20 / 0.45 | 3.50 / 4.07 | -12 / +2 % |
| Support: clamp radius (frame wall at 14 mm) | 14 mm | 10 / 20 mm | 4.29 / 3.79 | +8 / -5 % |
| Friction bulb-sheet | 0.2 | 0.1 / 0.4 | 3.87 / 4.12 | -3 / +3 % |
| Mesh and step | 60 x 4, 1 % | 90 x 6, 0.5 % | 3.97 | -0.3 % |

Also assumed, not varied: the bulb is elastic steel (a real bulb deforms and can fold: the R3
check shows that a deformable aluminium bulb acts like a much smaller rigid one); the hole is
drilled with no burr; the anodic layer's effect on friction is inside the friction range; the
flow curves' uniform strain is ours; the Voce curve saturates (no hardening past ~30 % strain).

## Bonding through anodising (R6): approach, no model

- Mechanism: the anodic layer (10-25 um, an insulator) must be cracked or cut so that metal
  meets metal. The oxide is brittle and cracks once the aluminium under it strains past a
  fraction of a percent, so where the sheet yields under the bulb or at the hole edge the layer
  breaks up; teeth or a knurl (as on bonding washers) cut it.
- Model chain: (1) this contact model gives, at the set state, the contact pressure p(x) and the
  contact area on the bulb face and the hole wall (CalculiX `CSTR` / `CDIS` output) and the
  plastic strain under it; (2) a breakdown criterion marks contact where the substrate strain
  exceeds the oxide's cracking strain (or where a tooth's indentation exceeds the layer's
  thickness); (3) in that area the real metal contact is A_r = F_local / H (H the hardness of the
  softer metal), split into n a-spots of radius a; (4) Holm constriction resistance
  R = (rho_1 + rho_2) / (4 a) per spot, combined in parallel with Greenwood's cluster term
  (rho / (2 a_cluster)) for the whole contact patch.
- Inputs it needs: oxide thickness and cracking strain (or the tooth geometry), hardness of the
  frame alloy and of the bulb, resistivities, and the set state (which needs the setting
  simulation, not built here).
- Can CalculiX carry it: steps 1-2 yes (contact pressure, area and strain are outputs); steps
  3-4 are post-processing in Python, or a thermal analogue in CalculiX (temperature for potential,
  `*GAP CONDUCTANCE` as a function of contact pressure for the constriction). It has no
  dielectric breakdown model.
