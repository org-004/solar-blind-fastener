# Installation: how modules are fastened to trackers today, and what it costs a watt

What crews and robots do today to fasten a module to a single-axis tracker, and the baseline the
program's measure is set against: **module-fastening cost per installed watt** (parts + crew time at
a loaded labour rate, over the module's watts). Sources read 2026-12-14 unless marked. Kinds:
**P** published, **D** derived from published figures, **E/ours** our estimate with its basis.
`data.csv` holds every input (value, kind, source, basis); `baseline.py` computes the result.

```
python3 -I research/installation/baseline.py
```

## Answer in brief

- **Today's lockbolt joint costs about 0.003 USD/W to fasten by a crew (0.0005-0.010)**: 0.23 % of the
  1.22 USD/W installed cost. That is also the most a fastener could save a watt: the joint made
  free and instant. Part price, not crew time, is most of it (central 1.16 USD of parts against
  about 50 person-s a module).
- Fastening is a small slice of module installation: whole-module crew labour (carry, lift, place,
  fasten) is 0.0004-0.045 USD/W (36-1,440 person-s a module across published rates), and the
  structural crew (piles, tracker, modules) 0.072 USD/W in NREL's benchmark.
- **Loose staging (the owner's understanding): confirmed for the tracker's structural lockbolts, not
  stated for the module lockbolts.** See "Staging" below.
- **Robots place modules; people still fasten**, except AES Maximo, whose second arm tightens
  clamps. No source publishes what fastening costs a robot.

## Results (output of `baseline.py`)

```
Module-fastening cost, crew, USD/W (parts + crew time at loaded rate)
method                     low   central      high  parts $/mod  person-s/mod
lockbolt               0.00049   0.00285   0.00986         1.16          50.4
bolt                   0.00084   0.00586   0.00950         2.76          69.2
single_bolt_clamp      0.00151   0.00361   0.01314         2.00          15.3
rivet                  0.00049   0.00305   0.01009         1.28          50.4

Context, USD/W
installed cost, US utility-scale tracking             0.9700    1.2200    1.2200
module installation labour (crew, whole module)       0.0004    0.0055    0.0449
NREL structural labour (piles+tracker+modules)        0.0658    0.0718    0.0718
lockbolt fastening share of installed cost (central): 0.23 %
Most a fastener could save, USD/W (today's lockbolt joint made free and instant): 0.00049 / 0.00285 / 0.00986

Costs a better fastener could remove, lockbolt baseline, USD/W (central [low-high])
1. part cost and part count                    0.00193 [0.00017-0.00720]
2. staging and alignment (handling)            0.00036 [0.00014-0.00100]
3. setting the fastener                        0.00029 [0.00010-0.00062]
4. crew skill (ironworker vs installer rate)   0.00017 [0.00007-0.00032]
5. two-sided access                            0.00015 [0.00005-0.00050]
6. inspection                                  0.00007 [0.00002-0.00025]
7. rework                                      0.00004 [0.00001-0.00030]
8. torque, marks and audits                    0.00000 [0.00000-0.00000]
9. bonding parts                               0.00000 [0.00000-0.00000]

Costs a better fastener could remove, bolt baseline, USD/W (central [low-high])
1. part cost and part count                    0.00460 [0.00039-0.00523]
2. staging and alignment (handling)            0.00036 [0.00014-0.00100]
3. setting the fastener                        0.00036 [0.00014-0.00100]
4. torque, marks and audits                    0.00026 [0.00007-0.00093]
5. crew skill (ironworker vs installer rate)   0.00023 [0.00010-0.00049]
6. two-sided access                            0.00015 [0.00005-0.00050]
7. inspection                                  0.00007 [0.00002-0.00025]
8. rework                                      0.00006 [0.00001-0.00037]
9. bonding parts                               0.00000 [0.00000-0.00023]
```

Cases: "low" takes every input's low column (with the largest module, 710 W), "high" every high
column (528 W module). Person-s a module and parts are the central case. The crew-skill line is the
premium if the same fastening time were paid at an ironworker's rather than an installer's median
wage; it overlaps the time lines and is not additive with them.

## R1: the steps of fastening a module today

| Method (tracker) | People, tools | Staged loose first? | Torque / checks | What bonds the frame | Published time |
|---|---|---|---|---|---|
| Lockbolt: 4 x 1/4 in (F8) Huck BobTail pin + collar a module (Nextracker NX Horizon) [S4] | pneumatic 244BT or A1100 swage tool + air compressor (regulator 43/68 psi; 85 psi) [S4]; crew size not stated | pin through frame and rail holes, collar on, swage [S6]; no hand-tight stage written for modules (see Staging) | none: swaged, witness marks; residual-torque audit impossible [S7]; manual: ±10 % on torqued fasteners elsewhere [S6] | through the fasteners: "modules to piers when fasteners are correctly installed" [S6] | < 5 s a lockbolt to set [S7]; no per-module figure found |
| Bolt + serrated flange nut, 4 a module (module makers' bolted mounting; DuraTrack HZ guide) [S8] | wrench / torque tool | nut threaded by hand, then torqued (ours) | M8 17-23 N m [S8]; torque mark on bolt head and part (NX practice) [S6]; audits by trained inspector [S7] | serrated nut or star washer (ours) | GameChange claims TwistClamp "increases install speed 400 %" over nut and bolt [S18] |
| Single-bolt clamp (Array RapidClamp, DuraTrack HZ v3; GameChange SpeedClamp) [S10,S11] | one bolt a module (Array); two bolts a module (GameChange) | clamp placed over frame edges, then torqued | torque (value not published in sources read) | integrated electrical bond [S10] | **11 s a module** (Array, First Solar Series 6) [S10]; TwistClamp: 2 workers, 18.25 s a module, 447 modules a worker-day after a 33 % fatigue cut [S18] |
| Rivet (GameChange Genius; 2016 MaxSpan) [S12,S13] | rivet gun; 2025 two-piece pin + tubular collar, gun cuts the pin | set into pre-punched module holes | non-torqued; "no torque checks over the project's life" [S12] | 2016: star washer [S13]; 2025: not stated | 2016: 85 MW project averaged 2.5 MW a week with a 20-person crew, staging included [S13] |
| Clip (FTC Pioneer Cinch Clip; FTC clamp for First Solar) [S3] | hand | slide-and-glide placement | none stated | not stated | FTC First Solar clamp about 1 person-minute a module; Pioneer 81 person-h/MWdc tracker + module assembly (710 W modules, controlled trial, DNV-reviewed) [S3] |

Whole-module crew rates (all fastening included): Rosendin's traditional crew 100-120 panels per
10-h shift, "four-person crew", panels 80-100 lb [S17]; AES: Maximo crews up to 24 modules per
person-hour, "nearly double traditional" [S16].

### Staging: are lockbolts staged loose before driving? (AC3)

- **Yes, for the tracker's structural lockbolts.** NX Horizon manual (PDM-000176), bearing-housing
  step: "Hand tighten the M12 pins and collars; do not swage these fasteners yet. M12 pins and collars
  will be swaged after row alignment in Task F" [S6]. Torque-tube blind rivets: all inserted "before
  any are swaged" [S6].
- **Not stated for the module lockbolts.** The Mount Module step reads: place the module on the
  rails "so that the holes in the frame align with the appropriate module rail holes", install the
  pin "through the module frame and module rail", fit the collar and swage [S6]. The module is
  located by its holes, not by loosely staged fasteners; nothing says all four are fitted loose and
  driven after.
- Every lockbolt is first fitted by hand: it "is initially assembled by rotating the collar relative
  to the bolt" before the tool swages it [S7]; a BobTail collar "can be pre-spun onto the pin by
  hand" [S19]. So a hand step per fastener exists either way.
- **Correction to the owner's understanding:** loose staging then driving is written for the
  structure's M12 lockbolts; for modules the sources show hole-located placement with each pin and
  collar fitted by hand and swaged. Confidence: medium. The manual was read through third-party copies
  and excerpts (Rev B/C/E), not Nextracker's controlled PDF; field practice may differ from the manual.

## R2: the baseline in USD/W

Inputs and bases are in `data.csv`. Summary:

| Term | Low / central / high | Kind, source |
|---|---|---|
| Wage | 20.00 / 25.55 / 38.45 USD/h | P, BLS solar PV installers, May 2025 (10th pct, median, 90th pct) [S1] |
| Burden | 54 % | P, NREL Q1-2024 [S2] |
| Module | 710 / 600 / 528 W | P (FTC/DNV 710 W [S3]; NREL 528 W [S2]); 600 W ours |
| Lockbolt part (pin + collar) | 0.03 / 0.29 / 0.95 USD | low D (NREL 3.3 USD/kg x 8 g, mass ours); central, high P list (Zoro) [S5] |
| Bolt + serrated nut | 0.07 / 0.69 / 0.69 USD | low D (NREL, 20 g ours); list (Zoro 100-pk) [S9] |
| Single-bolt clamp | 1 / 2 / 3 USD | ours: no published price |
| Crew time per fastener | handling, far-side hold, setting, marking, audit, inspection, rework | setting < 5 s for lockbolts P [S7]; the rest ours |
| Installed cost | 0.97 / 1.22 / 1.22 USD/Wdc | P: NREL Q1-2023 MSP [S14]; LBNL 2024 tracking projects [S15] |

No source separates fastening from the rest of module installation. Fastening time is therefore
built up per fastener (published setting time, our handling and checking times) and checked
against whole-module rates: the lockbolt's 50 person-s central is above Array's 11 s and
GameChange's 36.5 person-s for clamps (which include placing) and far below the traditional
300-1,440 person-s a module, so the time term is plausible but ours. List prices are small-pack
retail; utility-scale contracts are likely nearer NREL's 3.3 USD/kg (the low case).

## R3: robots

| System | Places | Who fastens | Stated rate | Stated limits |
|---|---|---|---|---|
| AES Maximo [S16] | module, from cradle, by vision/lidar | **lower robot arm tightens clamps** ("torque to attach") | > 1 module/min; crews up to 24 modules/person-h; 2 operators; 100 MW done (2026) | "expanding to" more clamps, rails and trackers: works with the clamps it is fitted for |
| Rosendin / ULC [S17] | module (9 suction cups), carriers 30-35 panels | people: "drive screws to secure it" | < 1 min a panel; 350 in 8 h with 2 people; 600 in 10 h (estimate) | slopes up to 30 deg |
| Sarcos (Mortenson 2022) [S20] | module by suction arm | people did the final attachment | not published; "almost 40 %" faster (claim) | proof of concept |
| Cosmic Robotics [S21] | module | people, after checking placement | 30-40 s a panel | robot lifts; fastening by hand |
| Comau Hyperflex [S22] | modules onto tube in a field station (blade) | operators ("two operators then secure the panel") | 60 modules/h/station, 17 operators per 2 stations; +30 % modules/h/operator (claims) | operators need training |
| Terabase Terafab V2 [S23] | modules onto torque tubes in a field line | reports conflict: robots fasten modules (one report) vs people unload and set assemblies on posts | 2-min line cycle, ~20 MW/week "ideally" | tuned to First Solar Series 7 + Nextpower trackers; final setting by people |
| FTC Pioneer partners [S3] | Libra Robotics places by slide-and-glide | RoboForce: robotic Cinch Clip insertion, proof of concept | none | not field-proven at scale |
| Leapting, Trinabot (library `mechanisms-and-fastening`, not re-read) | module on pre-built tracker | people | 60/h; 60-100/h | modules <= 30 kg (Leapting) |

What fastening costs a robot: **no source gives a figure.** What the sources show: robots that
fasten need a second arm and a fastener family they are tooled for (Maximo); the others leave
fastening and its tools, both sides of the joint, and the torque check to people.

## R4: where the money goes (lockbolt baseline, central [range], USD/W)

From the output above, ranked: part cost and part count 0.0019 [0.0002-0.0072]; staging and
alignment 0.0004 [0.0001-0.0010]; setting 0.0003; two-sided access 0.0002 [0.0001-0.0005];
inspection, rework < 0.0001; torque and bonding parts 0 for lockbolts. Against a bolted joint,
torque, marks and audits add 0.0003 [0.0001-0.0009] and parts 0.0046.

Gaps this suggests:
1. **Part cost and part count** is the largest term on every method; a fastener earns more by being
   one cheap part than by being fast. Its size depends on the price paid (list vs volume: 10x).
2. **The crew's fastening time is not where module installation's money is.** Placing modules
   costs 36-1,440 person-s each; a fastener matters there only if it lets a robot do the whole job:
   **one-sided setting and self-location** are what keep Rosendin, Sarcos, Cosmic and Comau from
   fastening by machine.
3. Torque checks matter only against threaded joints (0.0003 USD/W); lockbolts and rivets already
   avoid them.

## R6 (EPC bids): not done

Dropped as the spec's first SHOULD to drop; no EPC unit rate was searched for.

## Sources (read 2026-12-14)

- S1 BLS Occupational Outlook Handbook: solar photovoltaic installers; structural iron and steel workers (May 2025 wages). bls.gov/ooh
- S2 NREL/NLR Q1-2024 Solar Cost Benchmarks, PVSCM 2024 parameter file `UPV 2024Q1.txt` (data.nlr.gov/submissions/307, OEDI 8583)
- S3 FTC Solar press release on DNV study of Pioneer, 2026-11-19 (solarquarter.com); FTC First Solar clamp release, 2022
- S4 Howmet/HFS "Extending Tooling Life", Nextracker tooling guide (hfsindustrial.com .../nextracker_extending_tooling_life_guide.pdf)
- S5 Zoro listings: Howmet 1/4 in lock bolt pins MGPT-R8-10G (1500-pk $0.17/ea), BT98T-R8-6GA (10-pk $0.33/ea); collars 3LC-2R8G-MCT (250-pk $0.12/ea), 3LC-2R8G-PKT (10-pk $0.62/ea)
- S6 Nextracker NX Horizon 2.4.1 Short Rail Installation Manual PDM-000176 (Rev B 2019, Rev C, Rev E; third-party copies on scribd.com and a webflow summary)
- S7 J. Ness, Matrix Engineering, "A Tale of Two Solar Racking System Fasteners: Threaded vs. Lockbolt", April 2020 (hfsindustrial.com fastenercomparison_whitepaper_april_2020.pdf; commissioned)
- S8 Canadian Solar installation manual of standard modules (M8 bolt 17-23 N m, citing DuraTrack HZ guide)
- S9 Zoro: M8-1.25 class 8.8 flange bolt 16 mm 100-pk $56.85; serrated lock nut M8 100-pk $12.19
- S10 Array Technologies press release "RapidClamp", 2020-02-20
- S11 GameChange / Eclipse-M time study press release, 2024-04-03 (SpeedClamp two bolts a module)
- S12 pv magazine, "GameChange Solar launches new rivet connection system", 2025-10-10
- S13 GameChange 2016 rivet releases (85 MW, 2.5 MW/week, 20-person crew; star washer per library `mechanisms-and-fastening`); search summaries, page now 404
- S14 NREL, U.S. Solar PV System and Energy Storage Cost Benchmarks Q1 2023 ($1.16 MMP, $0.97 MSP)
- S15 LBNL Utility-Scale Solar 2025 Edition slides ($1.22/Wdc tracking projects online in 2024)
- S16 AES Maximo fact sheet, May 2025; Renewable Energy World / Electrek 2026 reports
- S17 ENR, "Rosendin Electric deploys custom robots", 2025-02-04; The Robot Report 2025-03-02
- S18 GameChange "447 modules per worker-day with TwistClamp", July 2020 (search summary; page now 404)
- S19 Titgemeyer / Howmet BobTail product pages (collar pre-spun by hand)
- S20 Construction Dive / The Robot Report on Sarcos-Mortenson trial, 2023
- S21 TechCrunch, Cosmic Robotics, 2025-04-16
- S22 Comau Hyperflex brochure 2023; pv magazine 2024-10-25 (EDP pilot)
- S23 pv magazine 2026-04-03 and 2026-11-12; Solar Power World 2026-03 (Terabase)
