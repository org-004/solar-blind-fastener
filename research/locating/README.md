# Locating: how far a module's slot lands from the rail's hole, and the capture a fastener needs

Question (task 704): when a robot or a crew sets a module on a single-axis tracker today, how far
do its mounting slots land from the rail's holes, and what capture range, lead-in, friction and
seating force must a self-aligning fastener have to close that without jamming?

Every figure is **published** (source and date read below), **derived** (from published figures,
basis stated) or **ours** (an estimate, basis stated). Nothing here is measured. Directions:
**lateral** = across the rail (along the torque tube, the slot's 7 mm width);
**along** = along the rail (across the tube, the slot's 10 mm length); **yaw** = in the module's
plane; **tilt** = out of it (rail roll or lean against the frame).

## Answer

| Placing device | lateral p95 / p99 | along p95 / p99 | yaw p99 | M6 capture lat / along (p99) |
|---|---|---|---|---|
| Robot with vision (Cosmic's published ±1 mm) | 3.48 / 4.49 mm | 2.90 / 3.67 mm | 0.63° | **3.69 / 1.37 mm** |
| Robot without a final look (Trinabot's ±10 mm) | 11.08 / 13.16 mm | 12.04 / 14.26 mm | 1.17° | 12.36 / 11.96 mm |
| Crew by hand (ours ±10 / ±15 mm) | 11.09 / 13.13 mm | 16.32 / 18.79 mm | 1.17° | 12.33 / 16.49 mm |

- **With vision, the tracker sets the error, not the robot.** Of the vision case's lateral worst
  case (9.43 mm), the robot's ±1 mm is 1.35 mm with its yaw; rail placement and squareness on the
  tube (T2, T4, T5: 3.7 mm weighted), the module's own tolerances (2.3 mm), the tube's sag
  (1.06 mm) and the rail hole (1.06 mm) are the rest.
  A self-aligning feature for a vision-guided robot must capture **about ±3.7 mm radially**
  beyond an M6 bolt's own play (±0.8 mm lateral, ±2.3 mm along), and **±3.5 mm** in an M8 slot.
- **Without a final look (or by hand) the error is 3-4x larger (capture ±12-16 mm)**: at a 30°
  lead-in the cone is 21.4 mm (robot) and 28.6 mm (crew) against the 23 mm free above the flange,
  and at 45° (12.4-16.5 mm) the push lifts the module (below). A robot without vision needs
  coarse guides (rail edge stops, a module jig) before any fastener feature; the fastener alone
  serves the vision case.
- **Lead-in (Whitney quasi-static theory):** for the vision case's 3.69 mm, a cone of half-angle
  30° needs 6.4 mm height, 15° 13.8 mm, 45° 3.7 mm; all fit the 23 mm.
- **Friction and seating force:** a part slides over the lead-in only while
  `alpha + atan(mu) < 90°`, and needs `F_z = F_x tan(alpha + atan mu)`. Set **from below**, the
  push lifts the module's corner (79.5 N share) before it drags the whole module (95.4 N at
  mu_rail 0.3) unless `alpha` is small: at 30° the module only slides without lifting when
  mu ≤ 0.1; at 15° when mu ≤ 0.3. Either keep the lead-in at **15-20°** with lubricated or
  smooth contact (mu ≤ 0.3), or have the robot hold the module down while seating (then F_z
  36-177 N for alpha ≤ 45°, mu ≤ 0.3: well inside any arm or rivet tool). Moving only the floating head (2 N/mm) needs
  F_x ≤ 7.4 N at 3.7 mm: negligible.
- **Wedging** (`theta > c/mu`, c = (D - d)/D) is not a risk: c = 0.14 (M6 bolt in a 7 mm slot)
  gives a limit of 16-82° against a tilt p99 of 1.06°. Thin plates (1.7-2.5 mm) leave little
  depth for two-point contact. **Jamming** is avoided while `F_x/F_z < 1/mu` at line contact;
  across the table F_x/F_z = 1/tan(alpha + atan mu) is 0.33-2.6, below 1/mu in every case.

## R1: the error budget (budget.csv, budget.py)

Each row of `budget.csv` is one contribution: half-ranges in x (lateral), y (along), yaw and
tilt, its distribution (all taken uniform: a tolerance band, not a 3-sigma), and a weight per
placing device. Yaw moves a hole by its arm: 200 mm laterally (holes at the 400 mm span, ±200
along the rail from the centre) and, for module and device yaw, 548 mm along (holes 1,096 apart).
Weights: 1 counts the term; **0.71 for the vision robot** on each rail's own position, because a
robot that sees both rails best-fits between them and each hole keeps half the rail-to-rail
difference (σ/√2); 0 where the device removes it (the vision robot sees the common tube yaw).
Combinations: worst case (sum), root-sum-square (normal, 1.960σ and 2.576σ) and a Monte Carlo of
|error| (seed 704, 50,000 draws) whose p95 and p99 are the answer.

| Id | Contribution | Half-range | Basis |
|---|---|---|---|
| M1 | Module hole rows across the width, 1,096 ± 2 | ±1.0 mm lateral | published (Jinko drawing, library `parts`) |
| M2 | Module hole spacing along, 400 mm span | ±0.5 mm along | ours (no maker publishes it) |
| M3 | Module length and width ± 2 mm (edge the gripper or crew references) | ±1.0 / ±1.0 mm | published (Suntech manual V2026) |
| M4 | Module squareness, diagonals within 3 mm | 0.08° yaw | ours |
| M5 | Frame bow 2 mm over the long side | 0.19° tilt | ours |
| T1 | Rail's locating hole in the tube, EN 1090-2 class 2 proxy | ±1.0 mm lateral | published proxy (library `parts`, run 424) |
| T2 | Rail set on the tube by clamp and jig | ±2.0 / ±2.0 mm | ours (GameChange's jig publishes no figure; the org's 10 mm tab gives ±3.90 / ±1.93) |
| T3 | Hole on the punched rail, ISO 2768-m | ±0.5 / ±0.5 mm | ours (class taken, standard not read) |
| T4 | Rail yaw on the tube after squaring by jig | 0.5° | ours |
| T5 | Tube straightness L/480 over 10.6 m → rail yaw | 0.41° | derived (A500, library `parts`, run 411) |
| T6 | Pile across-row ±15 mm over a 9,191 mm span → tube yaw | 0.19° | derived (Trina Agile manual, NX span; library `field`) |
| T7 | Tube twist between a module's two rails | 0.5° tilt; 0.87 mm along (100 mm rail height) | published limit (CS manual v3.3 §6.4; library `parts`, run 427) |
| T8 | Tube sag between bearings: neighbouring rails lean | 0.61° tilt; 1.06 mm lateral | derived: 124 x 3.0 tube, I = 2.09e6 mm⁴, 9.191 m span, 8 modules + tube w = 0.365 N/mm, M = wL²/8 = 3.85 kN m, Δφ = M·1.144 m/EI |
| D1 | Robot with vision | ±1.0 / ±1.0 mm, 0.1° | published (Cosmic, KUKA page); yaw ours |
| D2 | Robot without a final look (indexed to the tube) | ±10 / ±10 mm, 0.5° | published (Trinabot Buildex-D, library `mechanisms-and-fastening`); yaw ours |
| D3 | Crew of two by hand and eye | ±10 / ±15 mm, 0.5° | ours (no published figure) |

Pile errors along the row (±50 mm Trina, ±1.375 in E/W Array DuraTrack DA) and in height are
taken up by the tracker's brackets and bearings before the rails are set; only the across-row
error reaches the rails, as tube yaw (T6). The module rests centred on the tube in 1P, so its
mass adds no twist at set-down.

## R2: how modules are aligned today

| Who | How the module is located | What it copes with | Source |
|---|---|---|---|
| Crews (all trackers) | Set by eye to the neighbour's gap, slid until a staged bolt (M6/M8 + washer) drops through slot and rail hole, then torqued | the slot's play (±0.8 / ±2.3 mm for M6) plus the crew's hands; set-down ±10-15 mm (ours) | Suntech manual V2026 p.15 (bolts through the 400/790 holes) |
| GameChange Genius | AutoSpace&Square jig sets purlin spacing and squareness, "perfect module spacing" (no figure) | rail position and yaw (T2, T4) | pv-magazine-usa 2017-05-19 |
| Nextracker NX Horizon | Rails located by holes in the tube (rail position T1) | rail along the tube | library `parts` (NX manual PDM-000176) |
| AES Maximo | Image processing and AI place the module "with millimeter precision on the already pre-assembled module mounts", then screwed | not stated | heise 2026-04-01 |
| Cosmic Robotics (KUKA arm) | In-house vision detects the panel's position and orientation; ±1 mm; crews fasten and align | ±1 mm (D1) | KUKA solutions page, 2025-12 |
| Luminous (LUMI) | Learned vision-action policy aligns the vehicle to the next slot: median endpoint 1.65 cm; "lateral misalignment during the final placement phase" is the commonest failure | cm-level before the final move | AWS Physical AI blog 2026-08-12 |
| Trinabot Buildex-D | Vacuum, ±10 mm | ±10 mm (D2) | library `mechanisms-and-fastening` (run 083) |
| Sarcos (O-AMPP, with Mortenson) | Cameras find where; the arm places the panel "approximately where it needs to be clamped" | not stated | pv-magazine 2023-04-11 (search excerpt) |
| Terabase Terafab | Factory line with arms on site; no accuracy published | not stated | DOE success story 2023-05-30 |
| Comau Hyperflex, Charge Robotics | Factory-style blade or line pre-assembly; Charge's vision checks parts for quality; humans tighten at Comau | not stated | library `mechanisms-and-fastening`; MIT News 2025-03-12 (excerpt) |
| Leapting, Rosendin/ULC, Built Robotics | Leapting: AI-guided vacuum gripper, no specs; no locating figure found for the others (Built Robotics drives piles) | not stated | CleanTechnica 2025-04-25 (excerpt) |

No published use of drift pins or spacer jigs at the module-to-rail joint of a tracker was found;
no installer publishes the misalignment its crew copes with. Only Cosmic (±1 mm) and Trinabot
(±10 mm) publish a placement figure.

## R3: capture, lead-in, friction and force

- Free play a straight body passes without help: lateral `(w - d)/2 + (h - d)/2`, along
  `(L - d)/2 + (h - d)/2`, with slot w x L (7 x 10 for M6, 9 x 14 for M8; Suntech), rail hole h
  (ISO 273 medium 6.6 / 9.0, ours) and body d (6.0 / 8.0). Capture = p99 - free play.
- Lead-in: a cone or chamfer of half-angle alpha (from the insertion axis) captures a radial
  offset R if its height is `H = R / tan(alpha)`.
- Chamfer crossing (quasi-static, after Whitney 1982; derived here from the friction cone):
  `F_z = F_x tan(alpha + atan mu)`; the part sticks on the lead-in if `alpha + atan mu ≥ 90°`.
  F_x is what resists the lateral move: the module sliding on its rail (`mu_rail` x weight
  share, ours 0.3) or a floating head's return spring (SCHUNK AGE-F-XY 2.0 N/mm, library).
- Wedging (Whitney, lecture notes): two-point contact can wedge if `theta > c/mu`, `c = (D - d)/D`.
- Jamming (Whitney 1982): the insertion force must stay inside the friction cone of the
  contacts; at line contact `F_x/F_z < 1/mu`.

## R5: checking it later by simulation

A rigid-body contact model (MuJoCo, Drake or Bullet) needs: the slot, hole and lead-in as convex
pieces (a cone as a mesh or a stack of capsules), the module's mass and inertia, a compliant
support (lateral and angular stiffness, the compliance centre's height Lg), Coulomb friction per
pair (mu 0.1-0.5), soft-contact parameters small against 0.1 mm penetration, a time step that
resolves a 2-5 mm chamfer at the approach speed, and the error terms here as sampled initial
offsets. Check it first against a closed form: the chamfer-crossing force
`F_z = F_x tan(alpha + atan mu)` at constant lateral stiffness, and the wedging boundary
`theta = c/mu`; then against Whitney's published peg-in-hole insertion force histories (1982,
measured with an RCC; figures in Whitney, *Mechanical Assemblies*, 2004, ch. 10).

## Assumptions

- The slot's 10 mm length runs along the frame's long side, i.e. along the rail (Suntech Fig. 5
  shows slots on the long frame; orientation read from the drawing's layout, not a stated figure).
- Vendor ± figures are taken as uniform bands. A vision robot is assumed to locate the module by
  its edges (Cosmic "detects the position and orientation of the solar panel"), so module edge-to-
  hole tolerances count; a robot that sees the slots themselves would drop M3 and M4.
- The rail sits 100 mm above the tube axis (ours) for the effect of twist and lean.
- Friction values (mu 0.1-0.5, mu_rail 0.3) are ours; none was found for anodised aluminium on
  stainless or galvanised steel at these loads.

## Output (`python3 -I research/locating/budget.py`)

```
R1 misalignment of slot to rail hole at set-down (|error|; mm or deg)
device                direction   worst  rss95  rss99   p95   p99
robot with vision     lateral_mm   9.43   3.49   4.59  3.48  4.49
robot with vision     along_mm     6.87   2.92   3.84  2.90  3.67
robot with vision     yaw_deg      0.83   0.54   0.71  0.52  0.63
robot with vision     tilt_deg     1.30   0.92   1.21  0.89  1.06
robot without vision  lateral_mm  22.42  12.24  16.09 11.08 13.16
robot without vision  along_mm    20.42  12.89  16.94 12.04 14.26
robot without vision  yaw_deg      1.68   0.95   1.25  0.94  1.17
robot without vision  tilt_deg     1.30   0.92   1.21  0.89  1.06
crew by hand          lateral_mm  22.42  12.24  16.09 11.09 13.13
crew by hand          along_mm    25.42  18.06  23.74 16.32 18.79
crew by hand          yaw_deg      1.68   0.95   1.25  0.95  1.17
crew by hand          tilt_deg     1.30   0.92   1.21  0.89  1.06
p95/p99: Monte Carlo, seed 704, 50000 draws; rss: normal on summed variances

R3 capture beyond free play, at p99 (mm)
device                size  free lat  free along  capture lat  capture along
robot with vision     M6        0.80        2.30         3.69           1.37
robot with vision     M8        1.00        3.50         3.49           0.17
robot without vision  M6        0.80        2.30        12.36          11.96
robot without vision  M8        1.00        3.50        12.16          10.76
crew by hand          M6        0.80        2.30        12.33          16.49
crew by hand          M8        1.00        3.50        12.13          15.29

R3 lead-in for the M6 slot (radial capture R = larger of lateral and along)
device                R mm   cone height mm at alpha 15 / 30 / 45 deg
robot with vision      3.69   13.8 /   6.4 /   3.7
robot without vision  12.36   46.1 /  21.4 /  12.4
crew by hand          16.49   61.6 /  28.6 /  16.5
free height above the flange: 23 mm

R3 seating force F_z = F_x tan(alpha + atan mu); module 318 N, corner share 79.5 N
F_x: slide one corner on the rail 23.8 N; slide the whole module 95.4 N (mu_rail 0.3)
alpha  mu   F_z corner N  F_z whole N  lifts a corner from below?
   15  0.1          9.0         36.1  no
   15  0.3         14.7         58.9  no
   15  0.5         21.1         84.6  yes
   30  0.1         17.1         68.5  no
   30  0.3         25.3        101.2  yes
   30  0.5         36.1        144.4  yes
   45  0.1         29.1        116.5  yes
   45  0.3         44.3        177.1  yes
   45  0.5         71.5        286.1  yes

R3 wedging: tilt limit c/mu (deg) against tilt p99
M6: mu 0.1: 81.9, mu 0.3: 27.3, mu 0.5: 16.4
M8: mu 0.1: 63.7, mu 0.3: 21.2, mu 0.5: 12.7
largest tilt p99: 1.06 deg
```

## Sources (read 2026-12-14 unless stated)

- Suntech, Module Installation Manual V2026 (PDF pp. 12, 15):
  https://www.suntech-power.com/download/Installation-Guide/Installation-Manual_GLOBAL-2026.pdf
- D. E. Whitney, "Rigid part mating", MIT 2.875 lecture notes, 2004 (c = (D-d)/D; "Wedging can
  happen if θ > c/µ"):
  https://ocw.iti.hr/courses/mechanical-engineering/2-875-mechanical-assembly-and-its-role-in-product-development-fall-2004/lecture-notes/cls3_rgd_prt_mn4.pdf ;
  original: Whitney, "Quasi-static assembly of compliantly supported rigid parts", J. Dyn. Sys.
  Meas. Control 104 (1982) 65-77 (not read).
- KUKA, Cosmic Robotics solar panel installation (2025-12):
  https://www.kuka.com/en-us/industries/solutions-database/2025/12/automating-solar-panel-installation
- heise, AES Maximo (2026-04-01): https://heise.de/-11243190
- AWS Physical AI blog, Luminous Robotics (2026-08-12):
  https://aws.amazon.com/blogs/physical-ai/teaching-robots-to-see-how-luminous-robotics-is-accelerating-energy-infrastructure-construction-with-vision-action-ai/
- pv-magazine USA, GameChange AutoSpace&Square (2017-05-19): https://pv-magazine-usa.com/?p=15604
- US DOE, Terabase success story (2023-05-30):
  https://www.energy.gov/eere/solar/articles/success-story-putting-solar-energy-installation-autopilot
- pv-magazine, Sarcos O-AMPP (2023-04-11, search excerpt):
  https://www.pv-magazine.com/2023/04/11/us-company-develops-robotic-solution-to-address-installer-shortage/
- MIT News, Charge Robotics (2025-03-12, search excerpt):
  https://news.mit.edu/2025/charge-robotics-makes-solar-projects-cheaper-faster-portable-factories-0312
- CleanTechnica, Leapting (2025-04-25, search excerpt):
  https://cleantechnica.com/2025/04/25/meet-the-robot-replacing-four-workers-at-a-time-on-solar-projects/
- Array Technologies, DuraTrack DA Installation Guide §8.2.4 (pile tolerances; no rail tolerance):
  https://www.solaris-shop.com/content/DuraTrack%20DA%20Installation%20Guide.pdf
- Org library pages `parts`, `field`, `mechanisms-and-fastening` (sources of solar-bay-assembly
  runs 083, 171, 349, 411, 424, 427; their sources, not their conclusions).
