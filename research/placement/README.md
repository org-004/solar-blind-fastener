# Placement: how much of placing a module is aligning, and what a self-locating joint saves

The split of a crew's and a robot's module-placing time into carry / lift, set down, align holes,
insert and fasten; what aligning costs a watt today; and what a joint that captures the set-down
error itself (5 mm for a vision robot, 15-20 mm for a crew or a robot without vision) would save.
Builds on `research/installation/` (698: wages, module watts, lockbolt insert and fasten times),
`research/locating/` (704: set-down error p99) and `research/robotics/` (705: robot cycle, cost an
hour, people beside the robot); it does not redo them. Sources read 2026-12-14. Kinds: **P**
published, **D** derived, **E/ours** our estimate with its basis. Every input is in `data.csv`.

```
python3 -I research/placement/placement.py
```

## Answer in brief

**Self-location of the module is a smaller lever than the fastening step, for every user, in the
central case.** Aligning the holes costs **0.0003 USD/W** for a crew (16 of the 92 person-s we count
a module, 17 %; about 5 % of the 300 person-s published for a traditional crew), **0.0003** for a
vision robot and **0.0008** for a robot without vision, whose robot and three people wait while the
module is nudged onto the holes. A joint capturing 15-20 mm recovers 96-100 % of it (crew 0.0003,
robot without vision 0.0008 USD/W; 0.00005-0.0059 across the cases); a 5 mm capture recovers 99.5 % of a
vision robot's (0.0003) but only 34 % of a crew's (0.0001). That is **0.1-0.3x the 0.0029 USD/W of
698's fastening step** 0.0020-0.0026 USD/W less, and 0.0007-0.0012 below 705's robot-set fastener (0.0015). **The robot without vision gains most** (2.8x the crew's figure), and only there does it come
near the fastening lever: its aligning would have to take 14.8 s instead of our 8 s to match 705's
central saving, and in the high-cost case (320 USD/h robot, 20 s aligning) it saves 0.0059 USD/W
where 705's robot-set fastener loses money. Tightest margins: that 8 s against 14.8 s (ours, no
time study found); a crew would need 50 person-s of aligning, against our 16, to equal its own
fastening time; and a 5 mm capture leaves 0.5 mm over the vision robot's 4.49 mm lateral p99. The
other value of self-location, letting a robot without vision replace a vision robot, is the price of
the vision set an hour, which no maker publishes; it is not in these figures.

## Output

```
Crew placing a module, person-s by step (2 people; insert + fasten 698)
case                                                       low   central      high
  carry / lift                                            12.0      20.0      40.0
  set down                                                 4.0       6.0      10.0
  align holes                                              4.0      16.0      40.0
  insert fasteners                                        16.0      28.0      48.0
  fasten                                                  10.6      22.4      37.6
  total                                                   46.6      92.4     175.6
  align share of the steps                               0.086     0.173     0.228

Vision robot placing a module, s of its cycle by step
case                                                       low   central      high
  carry / lift                                            10.0      15.0      20.0
  set down                                                 3.0       4.0       5.0
  align holes                                              1.0       3.0       6.0
  align share of the cycle (705)                         0.025     0.050     0.067

Robot without vision placing a module, s of its cycle by step
case                                                       low   central      high
  carry / lift                                            10.0      15.0      20.0
  set down                                                 3.0       4.0       5.0
  align holes                                              2.0       8.0      20.0
  align share of the cycle (705)                         0.050     0.133     0.222

Aligning today, USD/W
case                                                       low   central      high
  crew                                                 0.00005   0.00029   0.00125
  vision robot                                         0.00004   0.00030   0.00176
  robot without vision                                 0.00008   0.00081   0.00586

Saving if the joint captures the set-down error, USD/W
case                                                       low   central      high
  vision robot, capture 5 mm (99.5 % captured)         0.00004   0.00030   0.00175
  crew, capture 5 mm (34.1 % captured)                 0.00002   0.00010   0.00043
  crew, capture 15 mm (95.7 % captured)                0.00005   0.00028   0.00119
  robot w/o vision, capture 15 mm (99.0 % captured)    0.00008   0.00080   0.00580
  crew, capture 20 mm (99.4 % captured)                0.00005   0.00029   0.00124
  robot w/o vision, capture 20 mm (100.0 % captured)   0.00008   0.00081   0.00586

Beside the fastening step, USD/W
case                                                       low   central      high
  698 lockbolt fastening, parts + crew time            0.00049   0.00285   0.00986
  698 lockbolt fastening, crew time only               0.00032   0.00092   0.00267
  705 robot-set fastener, (b) - (c2) at T = 5 s        0.00039   0.00149  -0.00045
  ceiling: bolted crew - TwistClamp crew labour        0.00318   0.00480   0.00821

Aligning time at which self-location would match the fastening lever
case                                                       low   central      high
  crew, person-s to equal 698 crew fastening time         26.6      50.4      85.6
  robot w/o vision, s to equal 705 central (T 5 s)        37.5      14.8       5.1
```

## R1: the split of placing time, and where each figure comes from

No time study, manual, paper or timestamped vendor video found splits module placing into steps
(searched 2026-12-14: tracker time studies by Eclipse-M for GameChange and Terrasmart publish only
totals; NREL's and RMI's time-and-motion studies are residential and split by task, not by aligning).
So, as the task says, the split is bounded by published whole-module rates and our step estimates:

| Step | Crew (2 people), person-s | Robot, s of cycle | Basis |
|---|---|---|---|
| carry / lift | 12 / 20 / 40 | 10 / 15 / 20 | crew ours (walk 5-10 m with 30-35 kg at ~1 m/s); robot D 705 cycle table (pick 10-20 s) |
| set down | 4 / 6 / 10 | 3 / 4 / 5 | ours; library KR 210 set step 3 s |
| align holes | 4 / 16 / 40 | vision 1 / 3 / 6; without vision 2 / 8 / 20 | ours: p99 set-down 13-19 mm (crew, no vision) and 4.5 mm (vision) from 704 to the ~1 mm play of an M6 in a 7 mm slot; without vision the people nudge it while the robot holds |
| insert fasteners | 16 / 28 / 48 | people, off the robot's path | 698 lockbolt handle + two-side, 4 a module |
| fasten | 10.6 / 22.4 / 37.6 | people, off the robot's path | 698 lockbolt set + inspect + rework |

Bounds that hold the estimates: GameChange TwistClamp's whole module, placing included, is 36.5
person-s (2 x 18.25 s, 2020, 698 S18), so carry + set + lock can be that short; Leapting's two people
beside a 41.7 s cycle have 83 person-s for align + insert + fasten, of which 698's lockbolt insert +
fasten is 50 central, leaving at most ~33 for aligning (our central 16, high 40 at the slowest case);
the whole crew labour between a bolted traditional crew (300 person-s, AES 2025) and TwistClamp,
0.0032-0.0082 USD/W, is a ceiling on anything a self-locating joint saves, and aligning is below it in
every case (a test checks it). Capture: a module whose set-down error is inside the capture on both
axes is not aligned, one outside it is aligned as today; error per axis is normal with 704's p99
(vision 4.49 / 3.67 mm, robot without vision 13.16 / 14.26, crew 13.13 / 18.79, lateral / along).

## R2: products and methods that already cut aligning, with their published rates

| Product / method | What locates the module | Published rate | Kind, source |
|---|---|---|---|
| GameChange TwistClamp (2020) | module hangs on a clamp and is twisted to lock; no holes to align | 18.25 s a module, 2 workers (36.5 person-s), placing included; 447 modules a worker-day | P, S1 |
| Array DuraTrack HZ v3 RapidClamp | one clamp over two frame edges, no frame holes; four fasteners to one | 11 s a First Solar Series 6 module (fastening) | P, S2 |
| FTC Solar Pioneer slide-and-glide (+ Cinch Clip) | module slides along the rail on a guided path, "reduces overhead lifts and fine alignment"; Libra Robotics places by it | ~81 person-h/MWdc for tracker mechanical assembly + module mounting (FTC time trials, 90 x 710 W, reviewed by DNV) = ~207 person-s a module including the tracker (D) | P/D, S3 |
| FTC Voyager clamp for First Solar (2022) | slide-and-glide with First Solar's SpeedSlot | "rapid installation", no figure | P, S4 |
| Nextracker shared self-locating rail (First Solar Series 6, 2018); NX Horizon "self-aligning module rails" | rail locates under two frames; one clamp set holds both | no figure ("reduces handling and install times") | P, S5 |
| Trina T-CLAMP | clamp pre-assembled on the purlin; module dropped in, nut driven | "up to 70 %" fewer module installation man-hours (vendor claim) | P, S6 |
| GameChange Genius (SpeedClamp, 2 bolts) and AutoSpace&Square jig | jig sets purlin spacing and squareness | whole tracker 28 % less labour than three 1P trackers (Eclipse-M 2024, 456 MW Texas) | P, S7 |
| Terrasmart TerraTrak 1P | not stated | 160.2 vs 181.8 man-h/MW (15 % faster, Eclipse-M, 2025) | P, S8 |

None of them publishes how much of its saving is aligning; the whole-module gap they show (36.5 vs
300 person-s, or a claimed 70 %) also contains fewer fasteners, no torque and less handling.
Alignment pins on the rail as a separate product were not found.

## Sources (read 2026-12-14)

- S1 GameChange, "447 modules per worker-day with TwistClamp", July 2020 (698 S18; page now 404)
- S2 pv-tech, "Array Technologies DuraTrack HZ v3 provides single-bolt per module clamping"; 698 S10
- S3 SolarQuarter, "DNV study highlights FTC Solar Pioneer constructability and robotics potential", 2026-11-19; FTC Solar white paper on automation-ready construction, 2025-11 (search summary)
- S4 PR Newswire, "FTC's novel clamping solution for First Solar modules enables rapid installation", 2022-11-08
- S5 pv-tech, M. Osborne, "NEXTracker provides error-proof rail alignment in First Solar Series 6 panel installs", 2018-08-24; Nextracker 10-K FY2025 (sec.gov)
- S6 Trina Solar, T-CLAMP data sheet (www-cdn.trinasolar.com/wwwstorage/sites/8/T-CLAMP.pdf), undated
- S7 GameChange, "Third-party time study demonstrates GameChange Solar's Genius Tracker is faster to install", 2024-04; library `fastener-design-targets` (AutoSpace&Square, pv-magazine-usa 2017-05-19)
- S8 pv magazine USA, "Study finds Terrasmart ... labor efficiency", 2025-12-02
- Not split by aligning: NREL roof-integrated PV time-and-motion (2023, residential); RMI SIMPLE BoS (2013, residential; PDF over 10 MB, not read)
