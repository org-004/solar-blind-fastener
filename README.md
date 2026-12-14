# Solar blind fastener

A feasibility study, by simulation, of a line of **self-aligning, self-grounding blind fasteners**
that hold solar modules to the rails of single-axis trackers, and fit most of the module frames and
rail systems sold today by different tracker makers.

## Build and check

One command on a fresh clone: `tools/check.sh` (makes `.venv`, builds the CalculiX solver with PaStiX, the default
for all simulations, then lint, types and tests; ends `check.sh: ok`). Details: `AGENTS.md`, `sim/README.md`.

## What it is for

Contractors bid for EPC work on how fast and how cheaply a crew or a machine can fasten modules.
Today's module fasteners (lockbolts, bolts and clamps) are made for two hands working from both
sides, are often staged loosely first to line a module up and then driven, and some need torque
checks. This project looks for a fastener that:

- is set from one side, so that a **robot is its first user** and a person with little training
  can set it as simply;
- **locates the module** on the rail as it goes in, so no loose staging step is needed;
- **bonds the frame to the rail** by itself, through anodising, with no separate washer, clip or strap;
- needs **no torque check** and has fewer parts a module than today's joints;
- keeps the joint's integrity: it holds the loads the module makers rate bolted joints for;
- can be made at a scale that supports **10 MW of solar a year** (in the order of 15,000 modules
  and 60,000 fasteners a year; derived, at about 650 W and four fasteners a module).

## How

1. Find a real gap: which frames, rails and fasteners are in use, how they are installed, and
   where a blind fastener of this kind would save time, parts or skill, with sources.
2. Design a solution to that gap and show by simulation that it is feasible: setting, holding,
   locating, bonding and manufacture.

There is **no bench test**: every figure comes from a simulation run at a commit, or from a
published source with its test conditions. The project positions itself before an ETL / UL 2703
evaluation; it claims no listing or compliance.
