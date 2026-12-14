# Robotics: what a fastener a robot can set alone is worth per installed watt

What robotic module installation costs a watt today, with people fastening behind the robot, and what
it would cost if the robot also fastened with no person beside it; and what share of the robot's
cycle and cost fastening is. Builds on `research/installation/` (task 698: crew baseline, wages,
module watts, robot survey) and does not redo it. Sources read 2026-12-14. Kinds: **P** published,
**D** derived from published figures, **E/ours** our estimate with its basis. `data.csv` holds every
robot input; crew inputs are read from `../installation/data.csv`.

```
python3 -I research/robotics/value.py
```

## Answer in brief

A fastener a robot can set alone is worth **about 0.0004-0.0015 USD/W** in the central case (robot
with one fastening tool at T = 2-5 s a fastener, or a second fastening arm), against 698's whole
crew-fastening baseline of 0.0029 USD/W, of which the lockbolt's parts are 0.0019. So **the robot lever
is no larger than the part-cost lever**, and it turns negative at T = 10 s: removing the two people who
fasten behind today's robots (36 % of the robot job's central cost) saves less than the robot time a
slow fastener adds, because an hour of robot costs 1.3-5.4 loaded wages. **The target is T ≤ 3 s a fastener
(plus a 1-3 s move) on the robot's own path** (break-even 3.1-6.5 s across the cases), or any
T ≤ 9 s if a second arm fastens while the first fetches the next module (Maximo's layout), which then
saves 0.0015 USD/W central (0.0004 low; a loss of 0.0005 in the high case, where the second arm's
cost outweighs the people it removes). The tightest margins: at T = 5 s the central saving is only 0.0004 USD/W
(1.5 s inside break-even); the low and high cases break even at 3.1-3.4 s, 1.1 s above T = 2; and the
robot's cost an hour, which decides all of it, is published by nobody (ours: 40/100/320 USD/h; vendor
saving claims imply 250-320). This does not support building the program around the robot alone; a
fast, cheap, one-sided fastener earns both levers, and the part price remains the larger certain one.

## Results (output of `value.py`)

```
Module installation cost, USD/W, labour + robot (parts excluded)
case                                                             low   central      high
(a) crew, whole module (698)                                 0.00044   0.00546   0.04486
(b) robot places, people fasten (today)                      0.00159   0.00606   0.02637
(c) robot alone, one tool, T = 2 s                           0.00144   0.00490   0.02537
(c) robot alone, one tool, T = 5 s                           0.00177   0.00568   0.02814
(c) robot alone, one tool, T = 10 s                          0.00233   0.00697   0.03275
(c2) robot alone, second fastening arm, T = 2 s              0.00120   0.00457   0.02682
(c2) robot alone, second fastening arm, T = 5 s              0.00120   0.00457   0.02682
(c2) robot alone, second fastening arm, T = 10 s             0.00132   0.00457   0.02682

Saving (b) - (c), USD/W, beside 698's crew fastening baseline
(b) - (c), one tool, T = 2 s                                 0.00015   0.00115   0.00099
(b) - (c), one tool, T = 5 s                                -0.00018   0.00038  -0.00177
(b) - (c), one tool, T = 10 s                               -0.00074  -0.00091  -0.00639
(b) - (c2), second arm, T = 2 s                              0.00039   0.00149  -0.00045
(b) - (c2), second arm, T = 5 s                              0.00039   0.00149  -0.00045
(b) - (c2), second arm, T = 10 s                             0.00027   0.00149  -0.00045
698 lockbolt fastening by crew, parts + time                 0.00049   0.00285   0.00986

Fastening's share and the target
share of (b)'s cost that is people fastening                   0.303     0.361     0.213
share of (c)'s cycle spent fastening, T = 2 s                  0.231     0.211     0.182
share of (c)'s cycle spent fastening, T = 5 s                  0.375     0.318     0.262
share of (c)'s cycle spent fastening, T = 10 s                 0.524     0.444     0.366
robot cycle (b), s a module                                     40.0      60.0      90.0
break-even T, one tool, s a fastener                            3.35      6.47      3.08
longest T hidden by a second arm, s a fastener                  9.00     13.00     19.50
robot cost, USD/h (input)                                       40.0     100.0     320.0
robot cost implied by vendor saving claims, USD/h              308.0     322.6     254.5
```

Model, per module (labour at 698's loaded wage, robot at its cost an hour, over the module's watts):
(a) = 698's whole-module crew time; (b) = (people operating + people fastening + robot) x robot
cycle; (c) = (people operating + robot) x (robot cycle + n (T + move)), one fastening tool on the
robot's path; (c2) = a second arm costing `arm2_frac` more fastens while the first places, so the
cycle is the longer of the two. Parts are excluded throughout (same joint in (a) and (b); the
fastener's part saving is 698's line 1). The "implied" line is what each case's vendor saving claim
(AES 50 %, Leapting 30 %, Trinabot 22 %) would need the robot to cost against Leapting's manual
benchmark of 960 person-s a module: a check on the robot cost input, not an input.

Readings: (b) is not cheaper than (a) at 698's central crew rate (300 person-s a module) and is
cheaper only against slow crews (high case, 1,440 person-s). Vendors' saving claims are against
manual benchmarks of ~960 person-s a module (Leapting), well above 698's central.

## R1: robotic module-installation systems

| System | Rate | People beside it, and for what | Stated cost or saving | Status | Source, date |
|---|---|---|---|---|---|
| AES Maximo | > 1 module/min (v3.0); crews up to 24 modules per person-h | robot "torque[s] to attach" (lower arm tightens clamps); crew of ~2.5 a robot implied (D: 60/h ÷ 24); safety switch held by operator; roles not stated | "50 % less time and cost", "reduces mechanical installation times by 50 %"; sold per installed module, price not published; per W missing | 100 MW at Bellefield CA (2026-03); ~15 MW by 2025-05; 5 GW pipeline target | R1 AES fact sheet 2025-05; R2 Electrek 2026-03-29 |
| Terabase Terafab V2 | 2-min line cycle per assembly; ~20 MW/week a line running 24/7 | robots fasten modules to torque tubes in the field factory (2026 reports); people unload assemblies and set them on posts (V1); crew per line missing | per W missing; "half the time" for module + tracker install (2023, V1) | commercial (2026-03); 457 MW Texas project (2026-11) | R9 pv magazine 2026-04-03, 2026-11-12; Solar Power World 2026-03 |
| Sarcos (Mortenson, Array) | missing | workers did final attachment | missing | proof of concept 2022; commercial launch planned 2024 (no later data) | R10 Construction Dive 2023 |
| Rosendin / ULC | 350-400 modules per 8-h shift (44-50/h) | 2-person crew "working collaboratively"; people drive the screws (698 S17) | "3x a standard 3-4 person crew"; cost missing | field demo Texas 2025-04; robot offered for sale 2025-05 | R4 Construction Dive 2025-04-14 |
| Comau Hyperflex | 60 modules/h a station | 17 operators per 2 stations; operators secure the panels | "+30 % modules/h/operator", "up to 35 % saving per panel", 270 man-h/MW in brochure table (unclear if baseline) | EDP pilot 3 MW of 122 MW, Spain (2024-25) | R11 Comau brochure 2023; IFR World Robotics 2025 |
| Leapting | 60/h; 600/day average; 400/day in Australia (7,140 modules in 22 days); pallet of 36 in ~25 min incl. loading; MMR 3.0 > 100/h | **1 operator + 2 people "to clamp the module"** | ~30 % installation cost; 33 % fewer labour hours a MW; 25 % shorter delivery | Culcairn NSW 2025 (~10,000 modules); MMR 3.0 at RE+ 2026 | R5 TaiyangNews 2026-02-13; RenewEconomy 2025-04-24 |
| Trinabot Buildex-D | 60-100/h datasheet; 600-700/day field | fastening not by robot (not stated otherwise); crew missing | 22.2 % module installation cost, 17.5 % installation time (Portugal) | shipped to Europe 2026 | R6 datasheet 2026-08-20; pv magazine press release 2026 |
| Cosmic Robotics (Sunstall) | 30-40 s a panel (698 S21) | crew aligns and fastens; plans a fastening tool so "one or two operators" suffice | missing | commercial with Sunstall 2025 | R7 KUKA case 2025-12 |

No maker publishes a robot price, lease or USD/W figure; an EPC (Sunstall) puts robotic cost
"roughly break-even in some applications" (R8, 2026-10).

## R2: the robot's cycle a module

No source splits pick, place/align and fasten. Published whole cycles: Leapting 25 min a pallet of 36
= 41.7 s a module including pallet loading (P/D); Cosmic 30-40 s; Maximo and Rosendin < 60 s;
Trinabot 36-60 s (60-100/h); Terafab 120 s a multi-module assembly. Bounded estimate (**ours**), for
the central 60 s cycle:

| Step | Seconds | Basis |
|---|---|---|
| pick from stack (incl. pallet reload, amortised) | 10-20 | Leapting's reload is inside 41.7 s; library: planned KR 210 pallet-to-set move 4.6 s |
| place and align | 10-20 | library: KR 210 module set cycle 18.7 s planned (with 3 s set) |
| move to the next slot | 10-20 | remainder of 40-90 s published cycles |
| fasten (robot alone, 4 fasteners) | 4 x (T + 1-3) = 12-52 | T = 2-10 s; move 1-3 s (library: fed rivet head 3.0 s start to start) |

Fastening is 18-52 % of the robot-alone cycle (T = 2-10 s, output above) and 21-36 % of today's
robot-job cost (people fastening behind).

## R5: what blocks full automation of the module step

- Fastening: Cosmic/Sunstall — crew still needed "to fasten the panels to the frames"; a fastening
  solution is planned "once means and methods are fully developed" (R7). Leapting lists "automated
  fastening" among future upgrades (R5). Sarcos and Comau leave the final attachment to people.
- Clamp and rail families: Maximo "quickly expanding to a wide range of clamps, rails and trackers"
  (R1): it fastens only what it is tooled for.
- Fastener handling: loading fasteners into a tool one at a time by hand, and tool length against
  the gap between parts (US 12,539,568, push-in fasteners for solar tables; R12).
- Economics and reliability, not arm speed: "just because you can place a panel doesn't mean it's
  efficient"; "reliability to match manual crews' installation rates", "cost & ROI" (R8, R5).
- Terrain and wind: Trinabot rated to 12 m/s wind and 17° levelling (R6); Rosendin to 30° slopes.
  Two-sided access: no source names it as a blocker for robots (698 lists it for crews).

## Sources (read 2026-12-14)

- R1 AES, Maximo fact sheet, May 2025 (aes.com/sites/aesvault.com/files/2025-05/Maximo-Fact-Sheet-May-2025.pdf)
- R2 Electrek, "This friendly robot just installed 100 MW of solar power", 2026-03-29
- R3 Trinabot/TrinaTracker launch release, 2026-09-24 (up to 90/h)
- R4 Construction Dive, "Rosendin robotic solar panel installers, Texas", 2025-04-14
- R5 TaiyangNews, S. K. Jonnak, "Evaluating Robotic Module Mounting For Utility-Scale PV Projects", 2026-02-13; RenewEconomy, Leapting at Culcairn, 2025-04-24
- R6 Trinabot Buildex-D data sheet, 2026-08-20 (www-cdn.trinasolar.com); pv magazine press release, TrinaTracker ships Buildex to Europe (600-700/day, 22.2 %), 2026
- R7 KUKA, "Automating solar panel installation" (Cosmic Robotics, Sunstall), 2025-12
- R8 T. G. Montague, Clean Power Consulting Group, "AI puts on a hard hat", pv magazine event slides, 2026-10
- R9 pv magazine 2026-04-03 and 2026-11-12; Solar Power World 2026-03 (Terabase Terafab V2)
- R10 Construction Dive, Mortenson pilots Sarcos robots, 2023
- R11 Comau Hyperflex brochure 2023; IFR World Robotics 2025 case study (EDP Peñaflor)
- R12 USPTO, "Systems and methods for installing push-in fasteners", US 12,539,568
