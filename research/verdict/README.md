# Verdict: the gap worth designing for, and the volume below which no blind fastener lowers the cost of a watt

1. **Gap** (`prior-art`, `listings`, `compatibility`): nothing sold, listed or claimed does B+A+S+T+F. That means a fastener that locates the module in the frame's existing 7 x 10 mm hole on an unmodified rail, bonds by its own geometry, is set from one side with no torque check, and fits >= 74 % of US module x tracker pairings. It must avoid Nextpower's frame/rail-feature alignment claims (US 2026/0370182, /0370180, /0058599, 2025/0233552) and its clip-tab bonding claim (US 2026/0085708).
2. **Bound** (`cost`, `catalogue`): at 60,000 fasteners a year (10 MW), no fastener examined lowers module-fastening USD/W against a lockbolt bought at volume (0.042 USD at 1 M, `cost`). A custom part costs **0.967 USD** bought (low case 0.228) against a largest saving price of **0.215 USD** (robot, 2 s). For catalogue rivet + added part pairs, **0 of 30** pass every gate. The cheapest pair that bonds costs **0.148 USD** and wins on price only by robot at <= 3.7 s, yet fails holding (0.66 of 1,621 N) and capture (0.3 of 3.7 mm).
3. **Break-even of a custom part** (`cost`; range ours, `verdict/bias.py`): **2,299,100 fasteners a year (374 MW a year** at four a 650 W module), central. The low-cost case gives **65,243 (11 MW)**. Correcting `cost.py`'s lockbolt bias (ours) puts it at **77,800-195,494 (13-32 MW)**.
4. **Prize** (`installation`, `robotics`, `placement`): the whole lockbolt joint costs **0.0029 USD/W** (0.0005-0.0099), **0.23 %** of 1.22 USD/W installed. A robot-set fastener adds **0.0004-0.0015 USD/W** and self-location **0.0003-0.0008**, which overlaps the robot figure. At 10 MW the joint is worth about 29,000 USD a year (ours: 0.0029 x 10 MW).
5. **Gates** (table below): holding >= 1,621 N; bonding <= 0.1 ohm after ageing and >= 4 points x 50 um x 150 N; capture 3.7 mm lateral / 1.4 mm along; fit >= 74 %; robot set time <= 3.1-6.5 s; price <= 0.215 USD (robot 2 s) or 0.086 USD (crew 2 s).

**What the owner decides:** design for the opening only for a volume of hundreds of MW a year, or for a custom part whose
tooling and setup cost is shown to be near the model's low case. Otherwise stop at the bound. Volume alone does not open
the catalogue route, because it fails on holding and capture, not on price.

## The gap (prior-art 703, listings 710, compatibility 697/706)

Open combinations after 703 and 710: **B+A+S**, **B+A+S+T** and **B+A+S+T+F** (B bonds by itself, A aligns, S one side,
T no torque check, F fits frames and rails as sold). Every aligning design found needs a feature on a co-designed frame
or rail (Nextpower's frame couplings, pin-locking rail and drop-in mount; FTC's hexagonal tube and rail). Every
self-bonding claim on a blind or screwless part is a maker's word or needs an added clip or washer. GameChange's 2016
rivet bonded with a star washer, which is 703's P04. The only maker-declared UL 2703 bond is ARaymond's PowAR Snap S,
an edge clip that does not locate. The design the gap implies: a one-sided, pull-to-set or push-to-set body that enters
the existing 7 x 10 mm c-Si flange slot (E2, 1/4-in class, grip 2.2-6.2 mm, `compatibility`). It centres the module
with its own lead-in (<= 15-20 deg, `locating`) and cuts through anodising with its own points (`bonding`). It needs no
rail feature, washer or clip. A strip variant (E5) for First Solar Series 7 lifts fit from 74.1 % to 82.1 %
(`compatibility`). How sure: medium, because certification directories refuse automated reads (`listings`).

## FTC Solar's Cinch Clip (Pioneer), settled as far as public sources allow (R3)

Read on 2026-12-14 (`listings.csv` row L17, beside 710's L08):

- **Torque: none.** FTC calls them "tap-in clips" that need "no torque tools, bolts".
- **One side: not published.** No archived datasheet (2022-09, 2023-06, 2023-08, 2024-01) or release says which side
  the clip is inserted from. RoboForce showed robotic Cinch Clip insertion only as a proof of concept (DNV study
  release, 2026-11-19).
- **Bonding by itself: claimed in press only.** The white-paper release says "Cinch Clips for structural and
  electrical bonding ... secure and bond each module ... no separate grounding wires". The datasheets say only
  "4 locking cinch clips". No manual or listing record naming the clip as the bonding means was reached. FTC has never
  archived an installation manual (Wayback CDX), and First Solar's Series 7 TR1 guide names no tracker's hardware.
- **Locating: no, not by the clip.** Alignment comes from FTC's own hardware: the hexagonal tube's "positive indexing
  of components", "self-aligning torque tube connections", the Python Clip rail and "Slide-and-Glide" module placement.

**It closes no open combination.** F fails because the clip works on FTC's rail only. A belongs to the rail, not the
fastener. B and S are unconfirmed. Even if FTC's manual named the clip as sole bonding means and showed it one-sided,
it would cover B+S+T on one co-designed rail, and B+A+S+T only by counting the rail's alignment. B+A+S+T+F stays open.
What would still change it: FTC's Pioneer installation manual (not public), or a UL record of the clip's bonding scope.

## The bound and the break-even (cost 707, catalogue 709)

| Figure | Value | Source and command |
|---|---|---|
| Custom candidate (blind rivet + stamped locator), bought at 60,000 a year | **0.967 USD** central (low 0.228), 77 % tooling + setup | `cost`: `python3 -I research/cost/cost.py` |
| Largest price that still saves vs lockbolt at 1 M (0.042 USD), robot 2 / 5 s; crew 2 s | 0.215 / 0.099; 0.086 USD | `cost` |
| Margin at 60,000, central, robot 2 s vs lockbolt at 1 M | -0.752 USD (low case -0.013) | `cost` |
| Break-even volume, central, robot 2 s, lockbolt at 1 M | **2,299,100** a year = 374 MW a year | `cost`; MW ours (x 650 W / 4) |
| Same, low-cost case | 65,243 a year = 11 MW a year | ours, `python3 -I research/verdict/bias.py` |
| Same, crew at any T, or robot at 5-10 s, vs lockbolt at volume | never (up to 100 M a year) | `cost` |
| Catalogue rivet + one added part: pairs passing every gate | **0 of 30** | `catalogue`: `python3 -I research/catalogue/catalogue.py` |
| Cheapest pair that bonds (Magna-Lok Al + stock external-tooth washer) | **0.148 USD**; saves by robot up to 3.7 s | `catalogue` |
| Its holding on published pull-out, against 1,621 N | 0.66 | `catalogue` (DIBt ETA-13/0255) |
| Its lateral capture in the 7.0 mm slot, against 3.7 mm | 0.3 mm | `catalogue`, `locating` |

**How the bound moves with `cost.py`'s bias (ours, R4).** `cost.py` prices a commodity lockbolt made at 6 M a year at
0.139 USD, 3.3 times the published volume price. At 1 M it prices it at 0.154 USD. Scaling only the machine and setup
terms cannot reach the published 0.042. Even at zero they leave 0.055 USD of material, tooling, heat treat, coating
and markup. So k = 0 is the floor. Two corrections, both ours:

| Correction (central) | Candidate at 60,000 | Break-even, fasteners (MW) a year |
|---|---|---|
| none (`cost.py`) | 0.967 USD | 2,299,100 (374) |
| machine + setup x 0 | 0.599 USD | 195,494 (32) |
| every cost item x 0.273 (lockbolt at 1 M = 0.042) | 0.264 USD | 77,800 (13) |

Both corrections over-correct. A published price at a 1 M order comes from a maker that runs tens of millions, so it
sets a lower limit on what a 1 M-a-year maker would charge. **The bound at 10 MW survives every correction**: the
candidate still costs 0.26-0.60 USD against 0.215. The break-even falls from hundreds of MW to tens of MW a year, so
the volume the owner must reach is uncertain by more than a factor of ten. Price is also not the only gate. No
published pull-out of a blind fastener over a 7 x 10 mm slot reaches 1,621 N, and volume does not change that.

## Gates a design must pass

| Gate | Number | Source |
|---|---|---|
| Holding | >= 1,621 N a fastener (790 / 1,400 mm span; 1,216 N at 400 mm), 1.5x test load, four a module | `catalogue` (library `mechanisms-and-fastening`) |
| Bonding | <= 0.1 ohm at 2x fuse rating after 200 thermal + 10 humidity-freeze cycles; >= 4 points a face x >= 50 um deep x >= 150 N; no stainless on zinc (0.70-0.75 V > 0.6 V) | `bonding` |
| Capture | 3.7 mm lateral, 1.4 mm along (vision robot p99); lead-in <= 15-20 deg | `locating` |
| Fit | >= 74.1 % of US pairings (E2); 82.1 % with the Series 7 strip variant | `compatibility` |
| Set time | robot alone breaks even at 3.1-6.5 s a fastener (one tool); <= 3.7 s for a 0.148 USD pair | `robotics`, `catalogue` |
| Price | <= 0.215 USD (robot 2 s) / 0.099 (robot 5 s) / 0.086 (crew 2 s) vs lockbolt at 1 M | `cost` |

## Checks

`research/verdict/verdict_test.py` runs `cost.py`, `catalogue.py` and `bias.py`. It checks that the break-even volume,
the 0.967 USD part price, the 0.148 USD cheapest bonding pair, "0 of 30" and the bias-corrected volumes quoted here
match their output: `python3 -I -m pytest -q research/verdict/verdict_test.py`.
