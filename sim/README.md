# sim: finite-element method for setting and pulling out the blind fastener

Every figure on this page is **simulated** (CalculiX 2.22, at the commit that lands this page,
with the command given) unless marked **published** (with source and test condition) or **ours**
(an assumption, with its basis). Nothing here is a test result and nothing claims compliance.

## Run it

| What | Command | Wall | Peak memory |
|---|---|---|---|
| Build the default solver (CalculiX 2.22 + PaStiX 6, SPOOLES 2.2 inside; sha256-checked sources; ARPACK, OpenBLAS and the Fortran runtime linked statically) into `.tools/ccx` | `sim/install_ccx.sh` (the landing check runs it; apt packages installed if missing; CI caches `.tools/ccx`). `sim/install_ccx.sh spooles` builds the SPOOLES fallback into `.tools/ccx-spooles` (53-64 s) | see "PaStiX" below, then 0 s | — |
| Closed-form check (R2), in the landing check | `.venv/bin/python -m sim.plate` | 0.05 s | < 20 MiB |
| Published-test check (R3), 10 axisymmetric cases | `.venv/bin/python -m sim.cases r3` | 198 s (5 parallel) | 52 MiB a case |
| Round hole, axisymmetric (R4) | `.venv/bin/python -m sim.cases r4` | 74 s (5 parallel) | 34 MiB a case |
| Sensitivities (R5) | `.venv/bin/python -m sim.cases sens` | 235 s (5 parallel) | 56 MiB a case |
| Flange 3D, surface-to-surface contact (R4 table): round and slot, 8 / 10 / 13 mm | `.venv/bin/python -m sim.cases d8 --jobs 2`, `... s2s --jobs 2`, `... slot_alt --jobs 3` | 29-45 min a case | 0.5-1.6 GiB a case |
| Flange 3D, node-to-surface (first runs, kept for the record) | `.venv/bin/python -m sim.cases flange --jobs 3` | 18-20 min a case | 1.3-2.1 GiB a case |
| 3D against axisymmetric (every edge clamped on a 28 mm square) | `.venv/bin/python -m sim.cases square --jobs 1` (opt-in `CCX_FAST=2`: 1.39x; `CCX_PASTIX=4`: 7.9x, see "PaStiX instead of SPOOLES") | 23 min | 1.4 GiB |
| One case by hand | `.venv/bin/python -m sim.pullthrough --help`, `.venv/bin/python -m sim.flange --help` | | |
| Slow test (R3 at 0.7 mm) | `.venv/bin/python -m pytest -m slow sim` | ~65 s | |
| Blind-side shapes over the slot (run 712): travel runs, then the tables | `.venv/bin/python -m sim.blindside_cases <group> --kind travel` (groups `baseline`, `families`, `size`, `sens`, `pos`), then `.venv/bin/python -m sim.blindside_report` | 46-79 min a case, 4-8 in parallel | 0.6-1.0 GiB a case (1.6 full model) |
| Tooth into anodised 6063-T5: 2 shapes x 2 metals x 25 / 10 um layers (713) | `.venv/bin/python -m sim.tooth_cases teeth --jobs 3` | 5.5-7.5 min a case | 0.4 GiB a case |
| Tooth sensitivities; Meyer/Tabor case; published ball test (713) | `... sens --jobs 4`, `... meyer --jobs 1`, `... ball --jobs 1` | 7-11 / 37 / 3 min | 0.2-0.6 GiB |
| Tables of the tooth checks, bond, tooth count and setting margin (713) | `.venv/bin/python -m sim.bond` (reads `sim/results/tooth_*.json`) | 0.1 s | |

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

### PaStiX is the default solver (run 724; measured in 720)

**Default: every run through `sim/ccx.py` and `sim/tooth.py` uses PaStiX with 1 thread; no variable needed.**
- Threads: `CCX_THREADS=<n>` (default 1; `CCX_PASTIX=<n>` is the older name, still read). When running jobs side by
  side give each 1 thread and keep jobs <= cores; 2-4 threads only for a single case alone on the host (8 shared cores:
  8 threads cost 15x the CPU).
- Fallback: `sim/install_ccx.sh spooles`, then `CCX_SOLVER=spooles` runs the SPOOLES build (`.tools/ccx-spooles`).
- `CCX_FAST=<n>` (after `sim/install_ccx.sh fast`) still runs SPOOLES-MT with `n` threads and wins over both.
- The check's plate case runs with PaStiX; the plate figure is in the table below (Landing check).

Run 724 (making it the default), figures:

| Check | aarch64 (Debian 13, GCC 14.2) | x86_64 (CI, Ubuntu 26.04, GCC 15) |
|---|---|---|
| Plate centre deflection, PaStiX 1 thread (in `tools/check.sh`) | 0.0908879 mm (-0.2568 % vs Mindlin) | 0.0908879 mm (-0.2568 %); difference 0.0000 % |
| Same with SPOOLES (before) | 0.0908879 mm | 0.0908879 mm |
| Full `square`, no variables set (`python -m sim.cases square --jobs 1`) | 3755 N at 2.84 mm, **592 s**, 688 MiB RSS, load ~1 (720: 3754.6 N, 2.842 mm, 578 s) | not run |
| CI, cold build / warm cache | | 11 min 26 s / 30 s (before: 2 min 25 s / 28 s) |

On Ubuntu 26.04 `libscotch-dev` has no static library and CMake is 4.x: the script copies the shared SCOTCH
libraries next to the binary (`.tools/ccx/lib`, found by rpath, so the cache alone is enough) and passes
`-DCMAKE_POLICY_VERSION_MINIMUM=3.5` to the fork's build. A build step that fails prints its log tail.

Text below is run 720's account (written when PaStiX was opt-in; its `.tools/ccx-pastix` is now `.tools/ccx`).

#### PaStiX instead of SPOOLES (run 720)

`sim/install_ccx.sh pastix` builds `.tools/ccx-pastix` (~1.5 min with 8 cores): the same ccx 2.22 sources
linked with **PaStiX 6** from the CalculiX author's fork (github.com/Dhondtguido/PaStiX4CalculiX, commit
`d6b493b`; CPU only, SCOTCH ordering, no PaRSEC, no CUDA). It needs more apt packages than the default
build: `cmake git libhwloc-dev libudev-dev libscotch-dev liblapacke-dev python3 pkg-config` (the script installs
them; versions in `.tools/ccx-pastix/BUILT_WITH`). Everything but libudev is linked statically. ccx 2.22 needs
the fork's API (`pastixResetSteps`, `IPARM_REUSE_LU`, ...); upstream PaStiX 6.3.2 builds but ccx does not compile
against it. The fork's tree needs three fixes at build time, all done by the script without touching ccx: it
assumes CUDA and PaRSEC headers (empty stand-in headers), it imports Python's removed `imp` module, and one
replacement string it generates code with is now a regex error (Python >= 3.12); `test/` and `example/` are not built.
Compiling ccx's `pastix.c` and `massless.c` needs `-Wno-error=implicit-function-declaration` (GCC 14).

`CCX_PASTIX=<n> .venv/bin/python -m sim.cases square` (any case run through `sim/ccx.py`) runs the case with the
PaStiX binary and `n` threads and makes every `*STATIC` step `*STATIC,SOLVER=PASTIX` (decks on disk and the case
modules are unchanged). It wins over `CCX_FAST` if both are set. **PaStiX takes `min(OMP_NUM_THREADS,
CCX_NPROC_EQUATION_SOLVER)` threads**, so both are set to `n` (ccx is built without OpenMP, so `OMP_NUM_THREADS`
only reaches PaStiX; `sim/probe_threads.py` needs `--nproc n --omp n --deck-solver PASTIX`). Unset, nothing changes.

Measured one run at a time, `nproc` 8, host load average 1-5 (it was 8-12 in run 718), rows in `results/threads.json`.
Speed-ups are against `CCX_FAST=2` measured in the same session (full 945 s; short 211 / 241 s, mean 226 s).
Same decks, same increments (462 iterations full, 110-111 short).

| Build, solver threads | Short wall | Short CPU | Full wall | Full CPU | Peak memory (full) | Load before (full) | Peak force | Travel | vs `square.json` |
|---|---|---|---|---|---|---|---|---|---|
| default (`-O`, SPOOLES), 1 (run 718) | 353 s | 341 s | 1450 s | 1383 s | 1443 MiB | 7-9 | 3754.6 N | 2.842 mm | 0 / 0 |
| `CCX_FAST=2` (SPOOLES-MT `-O3`), 2 (this run) | 211 s / 241 s | 272 / 329 s | 945 s | 1261 s | 1866 MiB | 2.5 | 3754.6 N | 2.842 mm | 0 / 0 |
| PaStiX, 1 | 114 s (2.0x) | 115 s | 578 s (**1.63x**) | 580 s | 689 MiB | 1.3 | 3754.6 N | 2.842 mm | 0 / 0 |
| **PaStiX, 2 (`CCX_PASTIX=2`)** | 70 s (3.2x) | 160 s | 345 s (**2.74x**) | 839 s | 708 MiB | 1.0 | 3754.6 N | 2.842 mm | 0 / 0 |
| **PaStiX, 4 (`CCX_PASTIX=4`)** | 44 s (5.1x) | 193 s | 183 s (**5.16x**) | 857 s | 630 MiB | 3.0 | 3754.6 N | 2.842 mm | 0 / 0 |
| PaStiX, 8 on a shared host | 390 s | 2986 s | not run | | 666 MiB | 3.2 | 2147.7 N* | | |

\* Short case: 2147.7 N at 1.0 mm in every build. 8 threads on a host with other jobs spin-wait against them (CPU 15x
the wall of 4 threads); do not set it above the cores you own.

Second 3D model (the 10 x 7 slot, 10 mm bulb flange case, to 1 mm travel; the solver stops at 0.96 mm as the force
falls; the load was 13 when the PaStiX row started, so its time is if anything pessimistic):

| Build, threads | Wall | CPU | Peak memory | Force at the last point |
|---|---|---|---|---|
| default, 1 | 1134 s | 1134 s | 1313 MiB | 976.3 N at 0.96 mm |
| `CCX_FAST=2` | 892 s | 1191 s | 1669 MiB | 973.2 N at 0.954 mm (-0.3 %: stopped one increment earlier) |
| PaStiX, 2 | 248 s (3.6x vs `CCX_FAST=2`) | 586 s | 671 MiB | 976.3 N at 0.96 mm (0.0 %) |

The plate check (`python -m sim.plate`) gives -0.26 % with `CCX_PASTIX=1` and `=2`, as with the default.
**Should it be the default (R4)?** Not changed here. On both 3D models PaStiX gives the same force and travel
as SPOOLES to 5 digits, in 1.63x (1 thread) to 5.2x (4 threads) less wall time than `CCX_FAST=2`, with 1/3 of its
memory, and **1 PaStiX thread is already 1.63x faster than `CCX_FAST=2`'s 2 threads while using half the cores**, so it
does not cost parallel jobs any cores: `CCX_PASTIX=1` is a strict gain (and 2 threads use 839 CPU-s against
1261). The caveat is the build: ~1.5 min and extra apt packages and a pinned 2021 fork patched at build time, on
checked on aarch64 only (CI is x86_64: not built there, not cached). Recommended next step: build it in CI
once, compare the plate figure on x86_64, then make `CCX_PASTIX=1` the default.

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

## Bonding through anodising (R6): approach (run 700; the tooth model below is run 713)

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

## A tooth through the frame's anodising (run 713) — simulated

Every figure here is simulated at the commit that lands this section, by `.venv/bin/python -m
sim.bond` from the cases in `sim/results/tooth_*.json` (commands in "Run it"), unless marked
published or ours.

**What it shows.** Every tooth modelled cracks the anodic layer through its whole thickness within
the first 1-6 um of depth, at under 7 N; bare metal reaches the tooth's flanks from ~31 um tip depth
(pyramid, 25 um layer) or 44-46 um (90 deg ridge). At the 50 um depth of the org's criterion a tooth
needs 41-46 N (pyramid) or 32-44 N (1 mm of ridge); **four teeth a face give 0.08-0.76 mohm, at
129-184 N a face**, and a 1/4 in structural blind rivet's setting force (>= 8.9 kN, published) is
**48 x** that. Force is not what limits the bond: a tooth's depth will be set by its height, and the
tightest figure is resistance with stainless teeth through 25 um (0.76 of 1 mohm).

### Model (`sim/tooth.py`)

| Input | Value | Kind |
|---|---|---|
| Shapes | "pyramid": axisymmetric cone of half-angle 70.3 deg (the Vickers pyramid's projected area 24.5 h^2); "ridge90": plane-strain 90 deg ridge, per mm (one tooth = 1 mm, ours) | ours |
| Tip | rounded 5 um (10 um in the sensitivities) | ours |
| Tooth metals | stainless A2-70 (Rp 450, Rm 700 MPa, ISO 3506-1 min) and carbon steel class 8.8 (Rp 640, Rm 800, ISO 898-1 min), elastic-plastic, full-integration elements | published minima; uniform strain ours |
| Frame | 6063-T5, EN 755-2 minimum (Rp 130, Rm 175), 1.7 mm on a rigid support | published minimum (`sim/materials.py`) |
| Anodic layer | 25 um and 10 um, bonded; E 28 GPa (sulfuric film in tension: Shimpo et al., J. Surf. Finish. Soc. Japan 54 (2003) 794, read 2026-12-14); hardness 4 GPa (criterion.py; 3-5 GPa intact: Sey et al., Materials 19 (2026) 3957), yield H/3; cracks where its largest principal strain passes 0.5 % (= 140 MPa / 28 GPa, the lower of Shimpo's 140-220 MPa strengths) | published / ours |
| Cracked through | first column of layer elements, top to bottom, all past the cracking strain | ours |
| Bare metal | once cracked through: the tooth's contact flank deeper than one layer thickness below the contact edge (fragments stay in that band; criterion.py's convention, on the simulated geometry with pile-up and tip blunting) | ours |
| Contact | penalty 1e7 MPa/mm surface-to-surface, friction 0.15; mesh 8 um, 4 elements through 25 um (2 through 10 um) | ours |
| Resistance | Holm (rho_Al + rho_tooth) / (4 a) on a circle of the bare area; n teeth in parallel plus Greenwood's cluster term for teeth on a 4 mm radius ring; rho as criterion.py | closed form (ours) |

### Checks (R2)

| Check | Simulated | Reference | Difference |
|---|---|---|---|
| Rigid pyramid into bare 6063-T5, force at 50 um | 40.2 N | Meyer, HB 60 (criterion.py): 36.1 N | **+11.6 %** |
| same | 40.2 N | Tabor, 3 x the model's flow stress at 8 %: 34.6 N | +16.3 % |
| same, mean contact pressure | 557 MPa | Tabor hardness 565 MPa | **-1.4 %** (the force is high by pile-up: contact radius 3.03 x depth against 2.80 geometric) |
| Published ball test: 1.59 mm WC ball, 800 N, anodised 6061-T6 (8.71 um layer): residual depth | 169.7 um | 170.58 um (Sey et al. 2026, sec. 3.3, Fig. 17e; published) | **-0.5 %** |
| same, impression width | 1005 um | 1010.68 um | **-0.6 %** |
| same, layer | cracked through at 11 N | cracked and fragmented at the indent's edge | agrees (qualitative) |
| Four stainless pyramids, 50 um through 25 um | 0.76 mohm (0.71 + 0.05 cluster) | closed form 0.37 mohm (criterion.py); WEEB published 0.43-0.59 mohm (S08) | +105 % on the closed form; +29 to +77 % on WEEB |

Commands: `... sim.tooth_cases meyer`, `... ball`, then `.venv/bin/python -m sim.bond`. The landing
check holds these recorded figures (`sim/tooth_test.py`); the solver run of the Meyer case takes
over a minute even on a coarse mesh (64-110 s measured), so it is a slow test
(`test_rigid_cone_into_bare_6063_matches_tabor`, +17 % force, +7 % pressure on the coarse mesh).

Gaps: the ball test is the nearest published case found, not a tooth: a blunt ball on 6061-T6 with
an 8.71 um layer, so it checks the substrate's plasticity and the contact far more than the layer;
the substrate curve is the EN 755-2 minimum (the paper's substrate reads HRB 50.2); the unloading
step does not converge in this build, so the residual is the loaded depth (extrapolated from
772 N to 800 N, +6 um) less Hertz's elastic recovery 3P / (4E*a) = 17.3 um. No published load or
strain at which a sharp tooth cracks an anodic layer through was found, nor any contact-resistance
against force through anodising: the cracking criterion rests on Shimpo's film tension tests, and
the resistance on the WEEB figure, which the simulated area over-predicts (a WEEB tooth's shape and
depth are not published, so the comparison is of order only).

### Tooth into the layer (R1)

| Case | Cracks through at: depth um / force N | Force a tooth at 25 / 50 um, N | Contact radius at 50 um, um | Bare metal from depth, um | Bare area at 50 um, um^2 |
|---|---|---|---|---|---|
| pyramid, stainless, 25 um | 5.5 / 0.9 | 13.4 / 46.1 | 136 | 31.1 | 13,846 |
| pyramid, stainless, 10 um | 4.0 / 0.3 | 10.7 / 41.6 | 140 | 12.4 | 41,768 |
| pyramid, carbon, 25 um | 5.5 / 0.9 | 12.1 / 43.0 | 131 | 30.3 | 12,274 |
| pyramid, carbon, 10 um | 4.0 / 0.4 | 10.5 / 41.1 | 139 | 12.6 | 40,612 |
| ridge90 (1 mm), stainless, 25 um | 2.1 / 6.9 | 31.7 / 44.2 | 39 (half width) | 45.7 | 18,813 |
| ridge90, stainless, 10 um | 1.2 / 4.0 | 19.8 / 33.1 | 52 | 17.6 | 113,055 |
| ridge90, carbon, 25 um | 1.9 / 6.4 | 29.4 / 38.5 | 33 | 43.7 | 16,512 |
| ridge90, carbon, 10 um | 1.4 / 4.3 | 18.6 / 32.1 | 51 | 18.3 | 111,817 |

Command: `.venv/bin/python -m sim.tooth_cases teeth --jobs 3`. Depth is the tip's below the
original surface; a case runs to 62.6 um of travel (tip 54-62 um; the carbon ridge on 25 um stops
converging at 56.6 um). The layer cracks long before the
tip passes it: under a sharp tooth the film is bent into the dent and stretched past 0.5 % around
the tip, as Sey et al. saw around a ball. The 25 um layer costs a pyramid at most +15 % force over
bare metal at 50 um (46.1 against 40.2 N): the closed form's 88 N a point (criterion.py, the film's
4 GPa on its projected area) overstates it, because the cracked film is pressed into the aluminium
rather than cut. Stainless and carbon steel differ little in force; the softer A2-70 ridge's tip
blunts (tip 54 um at 62.6 um travel).

### Tooth count and force a face (R3)

| Case | R a tooth at 50 um, mohm | Fewest teeth: electrical / with >= 4 points | R a face, 4 teeth, mohm | Force a face at 50 um, N | Least force a face (depth, teeth) |
|---|---|---|---|---|---|
| pyramid, stainless, 25 um | 2.84 | 3 / **4** | **0.76** | **184** | 147 N (44 um, 4) |
| pyramid, stainless, 10 um | 1.63 | 2 / 4 | 0.46 | 166 | 57 N (23 um, 6) |
| pyramid, carbon, 25 um | 0.77 | 1 / 4 | 0.21 | 172 | 91 N (36 um, 4) |
| pyramid, carbon, 10 um | 0.42 | 1 / 4 | 0.12 | 164 | 19 N (17 um, 4) |
| ridge90, stainless, 25 um | 2.43 | 3 / 4 | 0.66 | 177 | 173 N (46 um, 4) |
| ridge90, stainless, 10 um | 0.99 | 2 / 4 | 0.30 | 132 | 70 N (18 um, 4) |
| ridge90, carbon, 25 um | 0.67 | 1 / 4 | 0.18 | 154 | 150 N (44 um, 4) |
| ridge90, carbon, 10 um | 0.26 | 1 / 4 | 0.08 | 129 | 65 N (19 um, 4) |

Command: `.venv/bin/python -m sim.bond`. **The design point: four teeth a face, each >= 50 um deep,
<= 184 N a face, layer cracked through at every tooth, <= 0.76 mohm.** Electrically three
stainless or one carbon-steel tooth would do; four is the criterion's redundancy. A carbon-steel
tooth is 3.7 x lower in resistance (resistivity) but on aluminium it is a galvanic pair the
criterion's materials list does not include (stainless, aluminium, tin or zinc, S03), so it would
need a coating that the tooth then cuts. `research/bonding/criterion.py`'s target is **not
changed**: the simulation keeps it met (0.76 of 1 mohm with four stainless points) while showing
its two closed forms err in opposite directions: the force a point (88 N; 150 N target) is 1.9 x
over the simulated 46 N, and the resistance a point (1.50 mohm) is 1.9 x under the simulated
2.84 mohm. The four-point margin under 1 mohm falls from 2.7 x (closed form) to 1.3 x (simulated).

### Does the setting stroke give that force (R4)

| Figure | Value | Kind |
|---|---|---|
| Force at the head face at the end of setting, 1/4 in steel structural blind rivet (H-Lock 6.4, JC Fasteners datasheet A2D57G, F-max by grip) | 8.9 kN (grip 1.5-3.5), 10.2 kN (2.8-4.8), 10.6 kN (3.4-6.8) | published, read 2026-12-14 |
| Tool limit (Huck BV4500, pull force adjustable to 20 kN, Huck/Makita sheet 2022) | 20 kN | published |
| Needed a face (four teeth at 50 um), largest case | 184 N | simulated |
| **Margin** | **48 x** (8.9 kN / 184 N); 2.1 % of the setting force | |

The nose pushes the head with the full pull while the blind side clamps the stack, so the teeth
see the setting force at the end of the stroke (ours: force path). Two limits on the margin: the
retained clamp after the pintail breaks is not published for any 1/4 in structural rivet found,
and with this much force a tooth embeds until the head's flat lands, so the **tooth height, not the
force, sets the depth** (teeth 50-60 um high), and the head's flat face then takes the rest.

### Sensitivities (base: stainless pyramid, 25 um layer)

| Varied | Cracks through, um / N | Force at 50 um, N | Bare area, um^2 | R a tooth, mohm |
|---|---|---|---|---|
| base | 5.5 / 0.9 | 46.1 | 13,846 | 2.84 |
| layer E 80 GPa (nanoindentation-like, Sey et al. 75-85 GPa composite) | 8.4 / 3.1 | 49.9 | 12,730 | 2.96 |
| cracking strain 0.8 % (220 MPa / 28 GPa) | 6.9 / 1.5 | 46.1 | 13,846 | 2.84 |
| rigid tooth | 5.6 / 1.0 | 41.9 | 11,255 | 3.15 |
| tip radius 10 um | 5.5 / 1.0 | 46.6 | 14,130 | 2.81 |
| mesh 6 um | 5.3 / 1.0 | 46.9 | 14,784 | 2.74 |

Command: `.venv/bin/python -m sim.tooth_cases sens --jobs 4`. No assumption moves crack-through
past 9 um or the resistance more than 11 %; the bare-area convention (fragments held in a band one
layer thick) is the assumption not varied, and it is what the WEEB check says is pessimistic.

### What it lacks

- A fracture model: the layer is continuous after it cracks (so its force share is an upper
  bound) and the bare area is a convention, not a simulated separation of fragments.
- 3D: a real pyramid's edges and a ridge's ends; teeth interacting on the head; the head's flat
  face landing; tooth height tolerance across four teeth.
- Unloading and spring-back (does not converge here), retained clamp, micro-slip under 200 thermal
  cycles and the uplift loads, and the 5,000 A limited short-circuit: those need the set state of
  the whole fastener, a cyclic 3D contact model, and a coupled electro-thermal model with melting of
  the a-spots; out of scope, and lab tests in the end.
- The galvanised rail side (task R6, a SHOULD) was not modelled: zinc conducts, so a tooth there
  needs force, not cracking (research/bonding); stainless on zinc remains over the 0.6 V limit.

## Blind-side shapes over the 7 x 10 slot (run 712) — simulated

Which blind-side footprint, among shapes that pass the frame's 7 x 10 mm slot, holds 1,621 N
(and 1,216 N) on the 1.7 mm flange. Every figure here is **simulated** at the commit that lands
this section (CalculiX 2.22, the default build), with the command given; footprints are **ours**
unless marked published.

### Model (`sim/blindside.py`, cases `sim/blindside_cases.py`, tables `sim/blindside_report.py`)

- The flange, slot, contact (surface-to-surface, penalty 2e5, friction 0.2), C3D20R mesh, wall
  clamp and free edge, fracture criterion (hole-edge true tangential strain 0.30, ours) and peak
  (5-increment running median) are those of `sim/flange.py` (the R4 table above). The flange is
  **6063-T5 at EN 755-2 minimum** (Rp 130, Rm 175 MPa), the weakest temper named, unless a row
  says otherwise.
- The blind side is a rigid-like steel plate whose footprint is star-shaped about the 6.6 mm body:
  `round` (a formed bulb), `legs` (straight legs of a width, as split-leg / tri-fold rivets or
  folding wings), `bar` (two legs back to back: a toggle, folding wings, or a hammerhead that
  turns). Its forming is not modelled (R5 not done).
- **Permanent set is estimated** from each travel run: unloading parallel to the first, linear
  loading line (set = u(F) - (u0 + F / k), k = 2.8-7.9 kN/mm from the first two increments).
  Direct unloading runs (`--kind cycles`, one run per load level) are built in but stall at the
  first unloading increment on the full mesh (the hole's wall drags on the body by friction;
  3 of 3 at 1,621 N, `sim/results/blindside_setcheck.json`); on a coarse mesh (round 12 mm,
  0.79 kN) the direct set was 0.184 mm against 0.179 mm estimated (-3 %). The first loading
  line is a little softer than an unloading line, so the estimate errs a few per cent low.
- ">=" marks a run that ended (end of travel, or the solver stopping) with the force still rising.

### Joint limit (R2)

The limit is the lower of (a) the peak (edge fracture onset or the force maximum) and (b) the
force at which the permanent set reaches **1.15 mm, the set today's joint takes at 1,621 N on the
same flange in the same model** (the 1/4 in Huck BobTail's 16.8 mm head, **published**, library
`fastener-design-targets`, as a 16.8 mm round bearing; group `baseline`). Basis: UL 2703
(clause 21, mechanical loading) and IEC 61215-2 (MQT 16, static mechanical load) apply the design
load times 1.5 (the 1,621 N here includes it) and pass a mounting that holds without structural
failure or loosening; no numeric set limit was found in the open sources read (the UL text is
paywalled), and today's lockbolt joint passes them, so a new fastener should take no more set than
it does on the same flange (ours). A strict alternative, **0.3 mm** (ours: about a bonding
feature's bite, so that teeth stay seated after the test), is shown beside it: under it nothing
here holds 1,621 N, today's head included (1.27 kN).

Command: `.venv/bin/python -m sim.blindside_report` (prints the limit and every table below).

### Today's joint (group `baseline`)

| Case | Span mm | Outside slot mm2 | Peak kN (limit) | Edge fracture kN | Travel at 1.621 kN mm | Set after 1.216 / 1.621 kN mm | Force at 0.3 / 1.146 mm set kN | Joint limit kN (by) | Margin 1,621 / 1,216 N |
|---|---|---|---|---|---|---|---|---|---|
| lockbolt_head_d16.8 | 16.8 | 162.3 | >= 2.42 (end of travel) | not by 3.0 mm | 1.35 | 0.24 / 1.15 | 1.27 / 1.62 | 1.62 (set) | 1.00 / 1.33 |

### Families (R1), 1.7 mm 6063-T5

| Case | Span mm | Outside slot mm2 | Peak kN (limit) | Edge fracture kN | Travel at 1.621 kN mm | Set after 1.216 / 1.621 kN mm | Force at 0.3 / 1.146 mm set kN | Joint limit kN (by) | Margin 1,621 / 1,216 N |
|---|---|---|---|---|---|---|---|---|---|
| round_d13.2 | 13.2 | 77.5 | 2.47 (force maximum) | not by 5.0 mm | 2.63 | 1.03 / 2.26 | 0.96 / 1.24 | 1.24 (set) | 0.76 / 1.02 |
| legs3_w4_d16 | 16.49 | 46.7 | 2.15 (fracture onset) | 2.15 | 2.62 | 1.10 / 2.23 | 0.98 / 1.22 | 1.22 (set) | 0.75 / 1.01 |
| bar_w6_l16_across | 17.08 | 54.2 | 2.43 (fracture onset) | 2.43 | 2.04 | 0.47 / 1.81 | 1.12 / 1.44 | 1.44 (set) | 0.89 / 1.18 |
| hammer_w6.6_l9.6_across | 11.65 | 18.2 | 1.27 (fracture onset) | 1.27 | - | 2.53 / - | 0.75 / 0.97 | 0.97 (set) | 0.60 / 0.79 |

### Round bulb sizes (R3)

| Case | Span mm | Outside slot mm2 | Peak kN (limit) | Edge fracture kN | Travel at 1.621 kN mm | Set after 1.216 / 1.621 kN mm | Force at 0.3 / 1.146 mm set kN | Joint limit kN (by) | Margin 1,621 / 1,216 N |
|---|---|---|---|---|---|---|---|---|---|
| round_d11 | 11.0 | 35.5 | >= 1.57 (solver stopped) | not by 3.5 mm | - | 1.98 / - | 0.82 / 1.05 | 1.05 (set) | 0.65 / 0.86 |
| round_d12 | 12.0 | 53.6 | >= 1.75 (solver stopped) | not by 3.5 mm | 3.07 | 1.61 / 2.62 | 0.88 / 1.13 | 1.13 (set) | 0.70 / 0.93 |
| round_d14 | 14.0 | 94.4 | 2.69 (force maximum) | not by 5.0 mm | 2.34 | 0.72 / 2.01 | 1.03 / 1.31 | 1.31 (set) | 0.81 / 1.08 |

### Sensitivities of the 13.2 mm round bulb (R3)

| Case | Span mm | Outside slot mm2 | Peak kN (limit) | Edge fracture kN | Travel at 1.621 kN mm | Set after 1.216 / 1.621 kN mm | Force at 0.3 / 1.146 mm set kN | Joint limit kN (by) | Margin 1,621 / 1,216 N |
|---|---|---|---|---|---|---|---|---|---|
| round_d13.2_t1.5 | 13.2 | 77.5 | >= 1.76 (end of travel) | not by 4.0 mm | 3.44 | 1.97 / 2.92 | 0.73 / 0.97 | 0.97 (set) | 0.60 / 0.80 |
| round_d13.2_t2.0 | 13.2 | 77.5 | >= 2.68 (end of travel) | not by 4.0 mm | 0.99 | 0.17 / 0.76 | 1.37 / 1.72 | 1.72 (set) | 1.06 / 1.42 |
| round_d13.2_T6 | 13.2 | 77.5 | >= 2.58 (end of travel) | not by 4.0 mm | 1.84 | 0.34 / 1.47 | 1.19 / 1.54 | 1.54 (set) | 0.95 / 1.27 |
| round_d13.2_offset1.5 | 13.2 | 77.4 | >= 1.05 (solver stopped) | not by 0.9 mm | - | - / - | 0.94 / >= 1.09 | >= 1.05 (peak) | >= 0.65 / >= 0.87 |

### Position in the slot (R3)

| Case | Span mm | Outside slot mm2 | Peak kN (limit) | Edge fracture kN | Travel at 1.621 kN mm | Set after 1.216 / 1.621 kN mm | Force at 0.3 / 1.146 mm set kN | Joint limit kN (by) | Margin 1,621 / 1,216 N |
|---|---|---|---|---|---|---|---|---|---|
| round_d13.2_slot13_end_bound | 13.2 | 56.5 | >= 1.58 (end of travel) | not by 3.0 mm | - | 1.38 / - | 0.89 / 1.17 | 1.17 (set) | 0.72 / 0.96 |

Runs: `.venv/bin/python -m sim.blindside_cases <group> --kind travel` for `baseline`,
`families`, `size`, `sens`, `pos` (results in `sim/results/blindside_<group>.json`, 46-79 min a
case single-threaded, 0.6-1.0 GiB, 1.6 GiB the full model). "Outside slot" is the footprint's area
beyond the slot's edge; "span" its largest extent.

### What it shows

- **Strength is not the gate for a blind side that bears beyond the slot.** Round 13.2 mm
  (2 x the body), three legs to a 16 mm circle and a 16 x 6 mm bar across the slot peak at
  2.15-2.47 kN (1.33-1.52 x 1,621 N); a hammerhead that turns inside the slot's length
  (9.6 x 6.6 mm) reaches edge fracture at 1.27 kN (0.78 x), like the 8 mm bearing in the R4 table.
  The smallest round bulb shown to peak above 1.2 x 1,621 N is **13.2 mm** (12 mm stopped at
  >= 1.75 kN, undecided; 11 mm >= 1.57 kN).
- **Permanent set is the gate, and it is the flange's more than the shape's.** At 1,621 N every
  shape that passes the slot takes 1.8-2.3 mm of set (estimated) against 1.15 mm for today's
  16.8 mm head; across all shapes the force at a given set moves only 0.97-1.44 kN, because the
  1.7 mm T5 flange bends from the frame wall. Under R2's limit the best family is the **bar across
  the slot** (toggle or folding wings, 16 x 6 mm): 1.44 kN, **0.89 x 1,621 N**, 1.18 x 1,216 N;
  round 13.2 mm 0.76 / 1.02; legs 0.75 / 1.01; round 14 mm 0.81 / 1.08.
- **R3: no footprint that passes the slot holds 1,621 N with 1.2 x margin under R2's limit** on
  1.7 mm 6063-T5 (today's head is 1.00 x by construction). Flange and temper move it more than
  shape (round 13.2 mm): 2.0 mm 1.06 x, 1.5 mm 0.60 x, T6 0.95 x. Position: with both of the
  bulb's ends as near the slot's ends as a 1.5 mm off-centre body puts the nearer one (a 13 mm
  slot, a bound, group `pos`) 0.72 x against 0.76 x centred; the full off-centre model
  (`round_d13.2_offset1.5`) was stopped at 0.9 mm of travel for time and gives no margin.
- So the bound is the answer at 1,621 N: a blind side through the slot can match today's strength
  but not today's stiffness on a 1.7 mm T5 flange. At 1,216 N (400 mm span) the round, legs and
  bar hold at 1.01-1.18 x, short of 1.2 x.

### What it lacks

- Forming (R5) and a deformable blind side: the R3 check above shows a deformable aluminium
  tri-fold acting like an 8 mm rigid disc; a stainless or steel blind side is assumed here.
- Direct unloading on the full mesh (above): the sets are estimates.
- Published footprints and pull-out data of split-leg, toggle and folding-wing blind sides were
  not found in one search (McMaster lists tri-fold rivets without the formed span); the spans
  here are the envelope's 16 mm blind side and twice the body.
- R6 (wall time) is not done here; run 718 has since added `CCX_FAST=2` (above).

## PaStiX default against the recorded results (run 725)

Each case was re-run at `fc84139` with the default (PaStiX, 1 thread, `OMP_NUM_THREADS=1`; 6 jobs side by side on the
8-core, 9.9 GiB host, load average 2-6) and compared with `sim/results/<group>.json`. Every axisymmetric case that
differed by more than 0.5 % was run again with `CCX_SOLVER=spooles` on the same commit and host. Full rows:
`sim/results/pastix_recheck.json`. `pytest -m slow sim` passes with the default (3 passed, 168 s under that load).

| Class | Case (command) | Recorded | PaStiX | SPOOLES now | PaStiX vs record | Wall, record -> PaStiX |
|---|---|---|---|---|---|---|
| 3D s2s flange | `d8` slot10x7_d8 | 929.2 N at 1.621 mm | same | not needed | 0.00 % | 1736 -> 1042 s |
| 3D s2s flange | `slot_alt` slot10x7_d10_s2s | 1634.7 N at 3.588 mm | same | not needed | 0.00 % | 2212 -> 936 s |
| 3D node-to-surface | `flange` slot10x7_d10 | 976.3 N at 0.960 mm | same | not needed | 0.00 % | 1109 -> 410 s |
| Blind-side | `blindside_cases baseline --kind travel` lockbolt d16.8 | 2418.8 N at 3.000 mm | same | not needed | 0.00 % | 3072 -> 831 s |
| Blind-side | `families` round_d13.2 | 2465.8 N at 4.963 mm | same | not needed | 0.00 % | 4707 -> 1288 s |
| Tooth | `tooth_cases teeth` (8 cases) | crack-through 1.2-5.5 um at 0.34-6.93 N | same | not needed | 0.00 % | 339-447 -> 270-346 s |
| Tooth | `tooth_cases ball` | crack-through 5.03 um at 10.71 N | same | not needed | 0.00 % | 182 -> 130 s |
| Axisymmetric | `r4` round_d10 | 3985.9 N at 3.259 mm | 3972.8 N, 3.259 mm | = record | -0.33 % / 0.00 % | 72 -> 67 s |
| Axisymmetric | `r4` round_d9 | 3438.7 N at 3.320 mm | 3435.8 N, 3.123 mm | = record | -0.08 % / **-5.93 %** | 56 -> 56 s |
| Axisymmetric | `r3` eta_t0.5_d10 | 683.3 N | 696.0 N | = record | **+1.86 %** | 173 -> 130 s |
| Axisymmetric | `r3` eta_t0.7_d8 | 657.6 N | 647.5 N | = record | **-1.54 %** | 64 -> 56 s |
| Axisymmetric | `r3` eta_t1.0_d8 | 1026.3 N at 3.366 mm | 1039.9 N, 3.501 mm | = record | **+1.33 % / +4.01 %** | 57 -> 44 s |
| Axisymmetric | `r3` eta_t0.9_d10 | 1327.8 N | 1335.2 N | = record | **+0.56 %** | 73 -> 60 s |

Not tabled (all within 0.5 % and in the JSON): `r3` eta_t1.0_d10 -0.27 %, `r4` d8/d11/d13_head, `sens` mu0.1, eps_f0.20, mesh_fine.

Reading: on the 3D classes, the blind-side shapes and the tooth, PaStiX gives the recorded figures to every printed digit
and is 1.2-3.7x faster. On the axisymmetric class PaStiX differs from the record by up to 1.9 % in peak force and
5.9 % in travel at peak (in the 2D force plateau a different rounding moves the maximum along a flat curve; one case,
round_d9, changes its limit label from fracture onset to force maximum). SPOOLES on the same commit and host
reproduces every recorded axisymmetric figure, so the difference is the **solver**, not code drift. Use
`CCX_SOLVER=spooles` to compare an axisymmetric figure with the record at better than 0.5 %.
