# Working in this repository

For every agent that builds or edits here. The task says what to deliver; this file says how
to work. Tell a subagent you brief to read it first.

## Build and test

Python 3.13. The landing check is `tools/check.sh`: ruff lint and format check, mypy (strict) and
pytest on all Python in the repository; it ends `check.sh: ok`. Run it before every landing. CI
runs the same script on every push to `main`. It installs the pinned tools in `requirements-dev.txt`
into the git-ignored `.venv` on first run (about a minute once, a few seconds after).

- Setup is one command, `tools/check.sh`: it makes `.venv` (Python tools pinned in
  `requirements-dev.txt`) and builds the simulation solver with `sim/install_ccx.sh` (once, into
  `.tools/ccx`). The solver is pinned there: CalculiX 2.22 and SPOOLES 2.2 by sha256 of
  the sources; the apt packages (gfortran, ARPACK, OpenBLAS) are listed with versions in
  `sim/README.md`. The default solver is PaStiX (CalculiX 2.22 + the CalculiX author's PaStiX 6 fork; first
  build about 10 min with `cmake` and other apt packages, CI caches it), 1 thread, for every case and `sim/tooth.py`
  alike. Threads: `CCX_THREADS=<n>`; when running several jobs side by side keep 1 each (jobs <= cores; 8 threads on
  the shared host cost 15x the CPU), 2-4 only for one case alone. SPOOLES fallback: `sim/install_ccx.sh spooles`
  then `CCX_SOLVER=spooles`. `CCX_FAST=<n>` after `sim/install_ccx.sh fast` still runs SPOOLES-MT (slower than
  PaStiX). Never use OpenMP with SPOOLES (it changed the result by -8.5 %). Full `square`: 578 s on 1 thread, 183 s on 4 (`sim/README.md`).
- Format: `.venv/bin/python -m ruff format .` fixes formatting; `ruff check --fix .` fixes some lint.
- One test: `.venv/bin/python -m pytest path/to/name_test.py::test_name`.
- Tests are `*_test.py` files beside the code they test, plain pytest functions with type hints.
- A test that takes over a minute carries `@pytest.mark.slow`; the check skips it
  (`-m "not slow"`). Run slow ones with `.venv/bin/python -m pytest -m slow`.
- Scientific packages (numpy, scipy) are pinned in `requirements-science.txt`; `tools/env.sh science`
  installs them into `.venv`. Add new packages there, pinned.

## Where things go

The tree is the map: each directory holds one thing, with its tests beside the code, and each
file opens with a comment that says what it is. Research goes under `research/<topic>/`, one
README a topic, with its sources.

## Rules that are not checks

- **There is no bench test.** A figure is from a simulation run at a commit (with the command
  that reproduces it), or published (with its source, date read and test condition), or ours
  (an estimate, marked so, with its basis). Never present one kind as another.
- **A simulation is trusted only as far as it is checked** against published test data or a
  closed-form case; say which, and by how much it differs.
- **What "correct" means is the owner's.** Do not loosen a tolerance, a load or a test, or
  drop planned work, to make something pass. Leave it failing and say what you found.
- **No claim of compliance.** The project is a feasibility study before an ETL / UL 2703
  evaluation. Readings of standards and patents are an engineer's, not a lab's or a lawyer's.
- **The same result on every machine.** A test bounds counts, never wall-clock time.
- **Structure over prose.** A constraint becomes a test or a check first. A line in this file
  is the last resort. Do not write documents that restate the code.
- **`solar-bay-assembly` and `solar-bay-cell` are not changed from here.** What is taken from
  them is copied, with a note of the commit it came from.
- **Commits:** `Area: what changed`, then bullets in plain, complete sentences. No
  attribution line.

Units are SI: metres, newtons, pascals, seconds (millimetres in drawings and tables, labelled).
