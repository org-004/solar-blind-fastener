# What the mechanical-load tests require of a mounting joint after loading (722)

What UL 2703, UL 3703, IEC 61215-2 MQT 16 and two module makers require of a module mounting joint
after a static or cyclic mechanical load: permanent set, loosening, bonding after loading, and test
load vs design load. Sources are in [`sources.csv`](sources.csv) (L01-L20), all read 2026-12-14. No
standard was bought (out of scope): the UL and IEC texts are paywalled, so each row says whether
the wording was read in the standard itself (direct), or through a certifier's notice, a listee's
manual or a review (secondary). Figures are **published** (with source) or **ours** (marked).

## Table (R1, R2, R4)

| Requirement | Standard and clause | Figure or criterion | Source | Read |
|---|---|---|---|---|
| Static load: test load | UL 2703 Sec. 21 | **1.5 x design load**, applied uniformly, held **>= 30 min**; directions down, up, down-slope; design rating = applied test load / 1.5 | L04 | secondary (listee's manual describing its listing tests) |
| Static load: minimum design loads | UL 2703 Sec. 21 (21.4 per L08) | **10 / 5 / 5 lb/ft2** (479 / 239 / 239 Pa) down / up / down-slope | L04, L08 | secondary (L04); L08 is UL's own CRD citing "UL 2703 Sec 21.4" |
| Static load: pass criterion | UL 2703 Sec. 21 | after unloading, module and components inspected for **"permanent deformation which would adversely affect system safety or compliance"**; no numeric set or deflection limit | L04 | secondary |
| Static load: result | UL 2703 24.3 | "When tested in accordance with Section 21, the system shall have a load rating" (e.g. 75.3 / 33.4 / 5.0 lb/ft2, L05; 16.8 / 16.8 / 5, L06) | L03, L05, L06 | direct (clause quoted by Intertek); certification reports |
| Loosening: construction | UL 2703 6.4 (rev. 2019) | "Threaded fasteners without suitable clamp load are subject to loosening and/or fatigue failure"; tightening torque "shall result in a clamp load on the fastened joint that **exceeds the force that the joint can exert against the threaded fastener**"; threaded rod without clamp load: **6:1** on design load | L01 | direct (clause wording quoted by Intertek) |
| Loosening: construction | UL 2703 6.5-6.6 (rev. 2025, effective 2027-06-11) | separating load on each joint at the minimum design load rating estimated by free-body or FEA; clamp load by 6.5B/6.5D (**lock bolts by 6.5D**, mean clamp load tested); slip resistance = clamp load x static friction; "critical structural fastener" properties specified; manual gives the assembly method "torque, tightening sequence, and/or tooling" | L02 | direct for the quoted text; 6.5B-6.5F equations "see standard" (not read) |
| Clamping load factor | UL 2703 (2021 text) | "A minimum safety factor of **3:1** must be utilized for the clamping load" | L21 | secondary, **unverified** (page did not load); not used below |
| Tracker: mechanical | UL 3703 5.1, 6.1, scope 1 | parts of the tracker for mechanical support, bonding or grounding of modules comply with UL 2703 "and the applicable UL 2703 tests shall be applied" | L07 | direct (standard's preview pages) |
| Tracker: static load | UL 3703 Sec. 59 Mechanical Loading Test | **not read**: Section 59 (p. 92) is beyond the free preview; no secondary text found | L07 | not available |
| Tracker: cyclic load, set and loosening | UL 3703 CRD 62A (2017) | **15,000 cycles** (1.5 x a 10,000 baseline), alternating +/-, <= 2 Hz; **20 / 10 lb/ft2** down / up (958 / 479 Pa; **10 / 5** if the tracker stows within +/-10 deg above 50 mph); pass: no structural or mechanical failure, **no "visual permanent deformation that may adversely affect system safety or compliance"**, and for module securement **"there shall not be any shifting/movement"** | L08 | direct (CRD text) |
| Tracker: which joints | UL 3703 16.6 and CRD rationale | 62A applies to units with revolute or pinned joints in the bonding path (subject also names spring-clip securement); UL 2703 covers integrity "through construction means with conventional threaded fasteners, rivets, and fusion welding. **For other designs, a performance-based assessment is needed**" | L08 | direct |
| Module: static load test | IEC 61215-2:2021 4.16 (MQT 16) | test load = **gamma_m x design load, gamma_m >= 1.5**; min design load 1,600 Pa (test 2,400 Pa); maker's mounting, worst fixing distance; **1 h each side, 3 cycles** | L09, L10 | secondary (L09); clause numbers direct from contents (L10) |
| Module: pass criteria | IEC 61215-2 4.16.5; IEC 61215-1 cl. 8 (cl. 7 in 2005 ed.) | no intermittent open circuit during the test; no major visual defect; wet leakage as initially. Major visual defects include **"bent or misaligned external surfaces, substrates, frames, and junction boxes to the extent that the installation and/or operation of the module would be impaired"**; no numeric frame-set limit | L09, L11 | secondary |
| Maker 1: test vs design | Canadian Solar (CSI) manual v3.2, sec. 6 | manual loads are **test loads**; **test load = 1.5 x design load** (UL 61730, IEC 61215/61730); unbalanced design load <= **0.8 x test load**; 1P tracker, 10 x 7 hole: **2,800 / 2,400 Pa** (790/1,400 mm, F47 frame), 2,100 / 2,100 (400 mm); M6 6-9 N m, 16 mm washer | L12 | direct |
| Maker 1: set / loosening | Canadian Solar v3.2, sec. 6 | no limit on frame set; laminate sag <= **20 mm** under gravity only; "nuts with anti-loosening function" recommended; no frame drilling or modification | L12 | direct |
| Maker 2: test vs design | JinkoSolar Global A1.8, sec. 4; UL 61730 manual 2.3.3 | **maximum test load = 1.5 (safety factor) x design load**; tracker NEXTracker 1P, 400 mm holes: +/-1,800 to +/-2,400 Pa (by model) | L13, L14 | direct |
| Maker 2: set / loosening | JinkoSolar A1.8 sec. 4.2 | clamps "**must not deform the module frame**" (installation, no figure); tracker loads "based on Jinko's internal results and has not been evaluated by UL" | L13, L14 | direct |
| Makers: bonding | Canadian Solar 5.2; JinkoSolar UL manual | bonding left to UL 2703 / UL 61730 listed hardware; no post-load bonding criterion of their own | L12, L14 | direct |
| Other (not asked): FM | FM 4480 4.2.1 (2025) | rating = uplift held 1 min without ultimate failure; assembly holds **63 % of ultimate for 1 min "without any permanent deformation of any component of the photovoltaic panel or the attachment method"**; no pull-through | L18 | direct (free standard) |

## R2: bonding after loading in UL 2703

- **Order (published, secondary for the clause text):** bonding path resistance (Sec. 13) as
  received; conditioning, each on its own samples (L19: 3 samples in the UL 1703 text): temperature
  cycling 200 x -40/+90 C (Sec. 17), humidity-freeze 10 cycles (Sec. 18), bonding conductor 135 % and
  200 % (22.1b), limited short circuit; bonding path resistance **re-measured after each conditioning**
  (L04, L19). Limit: **<= 0.1 ohm** at 2 x the module's series fuse rating (L19, from the UL 1703 25.1
  text carried into UL 2703). Ours: <= 1 mohm as set (702).
- **Mechanical load (Sec. 21) is not a bonding conditioning** in any source read: PanelClaw's list of
  bonding conditionings omits it (L04); Kinetic's listing has separate test reports for the
  mechanical load test and for bonding (L05); SunBallast's lists the sections only (L06). So **UL 2703
  Ed.1 does not, as far as public sources show, re-measure bonding after the static load** (medium
  confidence: the clause text is paywalled).
- **UL 3703 does, for trackers whose bonding path relies on a joint that can move:** CRD 62A
  measures bonding path resistance (Sec. 42) within the first and the last 100 of **15,000 load
  cycles**, and monitors continuity in between at >= 20 x the cycle rate; any loss of continuity
  fails (L08, direct). The limit is Sec. 42's, not stated in the CRD (assumed equal to UL 2703's
  0.1 ohm, ours).

## R4: test load vs design load, and the 1,621 N basis

UL 2703 Sec. 21: test = 1.5 x design, design rating = test / 1.5 (L04, secondary); IEC 61215-2: test
= gamma_m x design, gamma_m >= 1.5 (L09); both makers' manuals tabulate **test** loads and state test
= 1.5 x design (L12, L13). UL 3703's cyclic test puts the 1.5 on the cycle count, not on the load
(L08). **The basis holds:** 1,621 N a fastener is Canadian Solar's 2,400 Pa uplift **test** load
over 2.382 x 1.134 m on four fasteners (2,400 x 2.701 / 4 = 1,621 N), so the **design** load is
**1,081 N** (ours, 1,621 / 1.5); at 400 mm, 1,216 N test is 811 N design. The UL 3703 cyclic
amplitude is far smaller: 10 / 20 lb/ft2 = **323 / 647 N** a fastener (ours, same module).

## R3: published flange deflection or set at a mounting point

**None found** that measures a module frame flange's deflection or permanent set at a bolted or
clamped mounting point under the test load. Nearest:

| Source | What | Figure | Kind |
|---|---|---|---|
| L15 Pander and Jaeckel 2025 | frame on a line support without cross beam, clamped long side | **first plastic deformation of the frame at 2.4 kPa** for a 1,303 mm span; **3.6 kPa** for the smallest module; peak stress in the clamping region "from the restriction of frame rotation by the clamp"; modules rated 5.4 kPa failed lab tests (photos, no mm) | FEM (bilinear Al, yield 235 MPa) + test photos |
| L16 Beinert et al. 2016 | framed vs frameless, clamped | whole-module displacement **54 mm** framed, 147 mm frameless at 2,400 Pa | FEM |
| L17 Hartley et al. 2019 | glass-glass and c-Si modules, sandbags to 2.4 kPa | whole-module deflection at centre / corner / mid measured and matched by FEM; no flange figure | measured (whole module) |
| L12 Canadian Solar | as installed, gravity | laminate sag <= 20 mm allowed | maker's limit |
| L20 this repo, 712 | lockbolt 16.8 mm head on 1.7 mm 6063-T5 flange | set **0.24 mm at 1,216 N, 1.15 mm at 1,621 N** | simulated (ours) |

Searched (2026-12-14): web for "module frame flange deformation clamp mounting point mechanical load
measured", "frame mounting hole bolted tracker permanent deformation measured", "frame flange local
deformation bolt mounting hole pull-through"; Fraunhofer ISE/CSP, Sandia/OSTI, MDPI results; makers'
manuals. Found only whole-module deflection, FEM, screw pull-out in rail profiles (not frames) and a
patent on through-bolt fatigue of frames (not opened).

## What gate the evidence supports

No standard or maker read sets a **numeric** limit on permanent set of a module frame or its joint
after the mechanical load test: UL 2703 Sec. 21, UL 3703 CRD 62A, IEC 61215 and FM 4480 all judge
set qualitatively, by whether it "adversely affects safety or compliance", impairs installation or
operation, or (FM, at 63 % of ultimate) shows at all. What they do limit is **loosening and
movement**: UL 2703 6.4/6.5 require a clamp load that exceeds the joint's separating force at the
design load, and UL 3703 62A allows **no shifting or movement** of module securement and **no loss of
bonding continuity** through 15,000 cycles, with a performance test expressly required for designs
other than conventional threaded fasteners, rivets and welds. The gate the evidence supports is
therefore functional, not "no more set than the lockbolt" (which stays ours): **(1)** at the design
load (**1,081 N**, ours from 1,621 / 1.5) the joint does not separate, i.e. it keeps clamp load
(UL 2703 6.4/6.5); **(2)** at the test load (**1,621 N**) no fracture, pull-through or loss of the
module, and after unloading the joint is still tight (residual clamp, no free play) with set at most
what leaves the bonding teeth seated (ours; 712's 0.3 mm "bite" is a placeholder for this, to be
replaced by the simulated tooth engagement); **(3)** bonding path resistance passes (**<= 0.1 ohm**
UL, <= 1 mohm ours) after loading: UL 2703 Ed.1 does not appear to require this after the static
load, but a tracker listing to UL 3703 should be planned for CRD 62A, i.e. bonding measured before
and after **15,000 cycles at 647 / 323 N** a fastener (20 / 10 lb/ft2; ours from the same module) with
continuity monitored, because a one-part fastener that bonds by its own teeth is likely to be
treated as an "other design". A design that meets (1)-(3) can take more set than the lockbolt and
still pass; one that takes less can still fail if its set leaves free play.
