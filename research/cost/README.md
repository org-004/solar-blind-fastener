# Cost: what a custom blind fastener costs to make at 10 MW a year, and the price and set time it must beat

What 1/4-in lockbolts and structural blind rivets sell for at each public quantity break, fitted to a
price-vs-quantity curve; what each reference part would cost a contract maker to make at 60,000 (10 MW a
year, four a module), 600,000 and 6,000,000 a year; and the region of part price P and set time T in which a
new fastener saves money per installed watt against today's lockbolt joint, by crew (`research/installation`,
698) and by a robot alone (`research/robotics`, 705). Their figures are read from their CSVs, not copied.
Sources read 2026-12-14. Kinds in `inputs.csv`: **P** published, **D** derived, **E/ours** our estimate
with its basis. `prices.csv` holds every list price with seller, date and source; `inputs.csv` every
cost input.

```
python3 -I research/cost/cost.py
```

## Answer in brief

**No part made at 60,000 a year can beat the lockbolt joint at a central cost.** The candidate blind
fastener (aluminium body, steel mandrel, stamped locating feature) costs a contract maker **0.74 USD** to
make and sells for about **0.97 USD** (0.23-4.5 USD across cases), 77 % of it tooling and setup spread
over too few parts. A new fastener saves money only below **0.33 / 0.30 / 0.25 USD** a fastener set by a
crew at T = 2 / 5 / 10 s, or **0.46 / 0.35 / 0.15 USD** set by a robot alone, and that is against 698's
small-pack list price of 0.29 USD for the lockbolt. Against a lockbolt bought at volume (published fit
0.11 USD at 60,000, 0.042 at 1,000,000; NREL's 0.03) the limits fall to **0.09 / 0.05 / 0.00 USD** by crew
and **0.22 / 0.10 / -0.10 USD** by robot. Only the low-cost case (0.23 USD) gets inside, and then only
against the list price (margins +0.02 to +0.24 USD, except a robot at T = 10 s) or with a robot at T = 2 s against a lockbolt bought
at 60,000 (+0.05 USD); against the lockbolt at 1,000,000 it misses by 0.013 USD even there. At the
central cost the price meets the limit only at about **170,000 a year** (robot, T = 2 s, list price) or
**2.3 million a year** (robot, T = 2 s, lockbolt at volume); by crew against a volume-priced lockbolt it
never does. The tightest margins: the low-cost case at robot T = 2 s, -0.013 USD against the lockbolt at
1,000,000; crew T = 10 s, +0.018 USD against the list price; and the model itself, whose central case
prices a commodity lockbolt made at 6 million a year at 0.139 USD, 3.3 times the published volume price
(low case 0.046, within 10 %). So part cost is not a lever at 10 MW a year: a custom part must either
share tooling with a catalogue rivet, be bought from a maker who already runs millions, or be priced
for the volume the program aims at rather than 60,000.

## Assumptions (ours)

- The fitted curve's quantity is the order (pack) size; the largest public break is 6,000 pieces, so
  60,000 and 1,000,000 are extrapolations (ours). The slope is fitted within part groups (one per part
  number), one slope a family; single-price parts do not set it.
- Crew: the new fastener's set time T replaces the lockbolt's set and two-sided hold (698: 4 + 2 s
  central); handling, inspection and rework stay as the lockbolt's. Robot: 705's robot alone with one tool
  against its robot placing while people fasten lockbolts. Parts: four a module.
- Tooling is paid over 3 years of volume (2-5); four production runs a year (2-8) at every volume, each
  run a setup, a heat-treat lot and a coating lot at the finisher's lot minimum.
- A contract maker's price is its cost plus 30 % (15-50 %); the venture's own margin is not added.
- The turned feature (c2) is printed for comparison; at 1.1-1.2 USD it is out at every volume.

## Results (output of `cost.py`)

```
(1) Published price each, USD, fitted price = a * Q^-b (Q = order quantity)
lockbolt   slope b = 0.341 from 9 list prices
blind      slope b = 0.220 from 9 list prices
                                                  Q=60,000 Q=1,000,000
lockbolt pin + collar (MGPT-R8-10G + MGC-F8)         0.110       0.042
structural blind rivet (Magna-Lok MGLP-B8-6)         0.122       0.066

(2) Cost to make, USD a piece (low / central / high), and contract maker's price
part                                        a year      low  central     high  price c
(a) lockbolt pin + collar, cold headed      60,000    0.091    0.353    1.448    0.459
(a) lockbolt pin + collar, cold headed     600,000    0.045    0.128    0.402    0.166
(a) lockbolt pin + collar, cold headed   6,000,000    0.040    0.107    0.308    0.139
(b) blind rivet, Al body + steel mandre     60,000    0.135    0.522    2.194    0.678
(b) blind rivet, Al body + steel mandre    600,000    0.056    0.163    0.584    0.212
(b) blind rivet, Al body + steel mandre  6,000,000    0.048    0.129    0.435    0.167
(c1) stamped steel locating feature         60,000    0.063    0.222    0.799    0.289
(c1) stamped steel locating feature        600,000    0.014    0.045    0.171    0.058
(c1) stamped steel locating feature      6,000,000    0.009    0.027    0.112    0.036
(c2) turned aluminium locating feature      60,000    0.327    1.172    4.254    1.524
(c2) turned aluminium locating feature     600,000    0.322    1.142    4.116    1.484
(c2) turned aluminium locating feature   6,000,000    0.321    1.139    4.105    1.480
(b) + (c1) candidate blind fastener         60,000    0.199    0.744    2.993    0.967
(b) + (c1) candidate blind fastener        600,000    0.070    0.208    0.756    0.270
(b) + (c1) candidate blind fastener      6,000,000    0.057    0.156    0.546    0.203

Central cost by item, (b) + (c1) candidate blind fastener, USD a piece
item                                        60,000   600,000 6,000,000
material                                     0.028     0.028     0.028
machine                                      0.110     0.110     0.110
tooling                                      0.403     0.043     0.007
setup                                        0.173     0.017     0.002
heat treat                                   0.017     0.003     0.003
coating                                      0.013     0.007     0.007

(3) Saving against the lockbolt joint, USD/W, central (698 lockbolt 0.29 USD)
part price P, USD             0.02    0.05    0.10    0.20    0.30    0.50
crew, T = 2 s               0.0021  0.0019  0.0016  0.0009  0.0002 -0.0011
crew, T = 5 s               0.0019  0.0017  0.0013  0.0007  0.0000 -0.0013
crew, T = 10 s              0.0015  0.0013  0.0010  0.0003 -0.0004 -0.0017
robot, T = 2 s              0.0030  0.0028  0.0024  0.0018  0.0011 -0.0002
robot, T = 5 s              0.0022  0.0020  0.0016  0.0010  0.0003 -0.0010
robot, T = 10 s             0.0009  0.0007  0.0004 -0.0003 -0.0010 -0.0023

Largest part price P that still saves, USD a fastener (698 lockbolt price per case)
set time          crew low crew cent crew high robot lowrobot centrobot high
T = 2 s              0.039     0.334     1.065     0.057     0.463     1.081
T = 5 s              0.013     0.301     1.016    -0.002     0.347     0.716
T = 10 s            -0.030     0.246     0.934    -0.101     0.153     0.107

Largest P, central, against the lockbolt bought at volume
set time          crew 698 lis  crew fit 60k   crew fit 1M robot 698 lis robot fit 60k  robot fit 1M
T = 2 s                  0.334         0.154         0.086         0.463         0.283         0.215
T = 5 s                  0.301         0.121         0.053         0.347         0.167         0.099
T = 10 s                 0.246         0.066        -0.002         0.153        -0.027        -0.095

Check: model (a) at 6,000,000 a year against published volume prices, USD
model (a) price, low / central / high              0.046     0.139     0.462
published: fit at 1M 0.042; NREL 3.3 USD/kg x 8 g 0.030

Verdict at 60,000 a year: (b) + (c1) candidate blind fastener
price from a contract maker, central 0.967 USD (low-cost case 0.228)
margin = largest P - price, USD    698 list 0.29       fit 60k        fit 1M
central price, crew, T = 2 s              -0.633        -0.813        -0.881
central price, crew, T = 5 s              -0.666        -0.846        -0.914
central price, crew, T = 10 s             -0.721        -0.901        -0.969
central price, robot, T = 2 s             -0.504        -0.684        -0.752
central price, robot, T = 5 s             -0.620        -0.800        -0.868
central price, robot, T = 10 s            -0.814        -0.994        -1.062
low price, crew, T = 2 s                  +0.105        -0.075        -0.143
low price, crew, T = 5 s                  +0.072        -0.108        -0.175
low price, crew, T = 10 s                 +0.018        -0.162        -0.230
low price, robot, T = 2 s                 +0.235        +0.054        -0.013
low price, robot, T = 5 s                 +0.118        -0.062        -0.129
low price, robot, T = 10 s                -0.075        -0.255        -0.323

Volume a year at which the central price meets the largest P (central)
                                   698 list 0.29       fit 60k        fit 1M
crew, T = 2 s                            324,837         never         never
crew, T = 5 s                            424,926         never         never
crew, T = 10 s                           883,911         never         never
robot, T = 2 s                           169,807       512,361     2,299,100
robot, T = 5 s                           297,111         never         never
robot, T = 10 s                            never         never         never
```

## A special from a maker: sourced tooling and setup (714)

```
python3 -I research/cost/special.py
```

**Answer.** With published tooling and setup in place of ours, **no special gets under 0.215 USD at 60,000 a
year** (robot T = 2 s, lockbolt at 1 M): the closest, a stock Magna-Lok bought at its published volume price
plus the special's own head die, setup and a stamped locating feature (route `published`, low case), costs
**0.312 USD and misses by 0.097 USD** (central 0.468, misses by 0.253). The break-even at T = 2 s, central,
falls from 711's **2,299,100 a year (374 MW)** to **1,089,845 (177 MW)** for a special on a maker's shared
rivet line (`shared`; low / high 554,279 / 2,767,832 = 90 / 450 MW) and to **207,742 (34 MW)** on published
stock-rivet prices (`published`; low / high 119,223 / 415,139 = 19 / 67 MW). At T = 5 s only `published`
breaks even, at 1.5-3.0 M a year (250-488 MW). The stamped locating feature's progressive die
(15,000-45,000 USD, S12) is now the largest single term: about 0.17 USD a part at 60,000 a year over 3 years.

R1 (`specials.csv`, 14 figures, read 2026-12-14; S15 added by 715): cold-forming tool set 5,000-25,000 USD (S1, Today's
Machining World); a simple headed die set "low-to-mid four-figure" USD (S2, Guling 2026); cold-headed special
price index 140 / 100 / 75 at 10k / 100k / 1M (S3); former tool change 10-15 min (S5, Hatebur CM 725) against
8-16 h in-machine (S6, US 4898017); custom-rivet minimum 25,000 (S8) and runs from 50,000 (S14, C&L Rivet);
progressive die under 100 mm strip 15,000-45,000 USD (S12, ABIS 2026); Chinese listings of custom or
interlock structural rivets with MOQ 5,000 and tiered prices, and one that charges an unpublished tooling fee
for customized samples (S9-S11, kind Q). **No blind-fastener maker publishes a tooling charge or a price for a
special** (Howmet, Stanley/POP, SFS, Gesipa, Bralo, Avdel searched); the figures are cold-forming and stamping
references, so `special_inputs.csv` brackets each replaced input (low = the cheapest source, high = the
dearest, central = their geometric centre or midpoint, ours). Only tooling and setup are replaced: machine
rates, markup (30 %), runs (4 a year) and materials stay cost.py's central values, so `new` and `shared` keep
711's machine-rate bias; `published` avoids it for the rivet. Assembly tooling and the stamped part's setup
have no source and stay ours. 60,000 a year in 4 runs is 15,000 a run, under the published custom minimums
(25,000-50,000): a maker would ask for 1-2 runs a year, which lowers setup slightly and changes no verdict.

```
R1: 15 sourced figures (P 11, Q 4, E 0) in specials.csv; replaced inputs in special_inputs.csv
Largest price that saves, robot alone, lockbolt at 1M (0.042 USD): T = 2 s 0.215, T = 5 s 0.099 USD
cost.py unchanged (711): candidate 0.967 USD at 60,000; break-even T = 2 s 2,299,100

(1) Price of the special at 60,000 a year, USD (tooling + setup share)
route                      low           central              high
new              0.517 ( 58%)     0.720 ( 70%)     1.408 ( 85%)
shared           0.401 ( 46%)     0.575 ( 62%)     1.119 ( 81%)
published        0.312 ( 49%)     0.468 ( 66%)     0.866 ( 82%)

(2) Break-even volume, fasteners a year (MW a year at 4 x 650 W)
route, T                               low               central                  high
new, 2 s                   910,729 (  148)     1,535,407 (  250)     3,658,956 (  595)
new, 5 s                     never (never)         never (never)         never (never)
shared, 2 s                554,279 (   90)     1,089,845 (  177)     2,767,832 (  450)
shared, 5 s                  never (never)         never (never)         never (never)
published, 2 s             119,223 (   19)       207,742 (   34)       415,139 (   67)
published, 5 s           1,539,212 (  250)     1,995,041 (  324)     3,002,202 (  488)

(3) Margin at 60,000 a year against 0.215 USD (robot T = 2 s, lockbolt at 1M), USD
route              low   central      high
new             -0.302    -0.504    -1.193
shared          -0.186    -0.360    -0.904
published       -0.097    -0.253    -0.651

MOQ check: 60,000 a year in 4 runs = 15,000 a run; published custom-rivet minimum 25,000 an order (S8)
```

## A one-part special: features in the rivet's own head (715)

```
python3 -I research/cost/onepart.py
```

**Answer. Yes, a one-part special pays at 10 MW a year in the low and central cases, and only on the
`1p-published` route.** A stock Magna-Lok at its published volume price (0.122 USD at 60,000) with
locating and bonding features formed under its head by a modified die set, and no second part, costs
**0.133 / 0.186 / 0.523 USD** (low / central / high) at 60,000 a year: margin against 0.215 USD (robot
T = 2 s, lockbolt at 1 M) **+0.082 / +0.029 / -0.308 USD**, break-even **13,740 / 45,137 / 218,457 a
year (2 / 7 / 35 MW)**. On a maker's shared line with the model's machine rates (`1p-shared`) it misses
in every case without bias (0.222 / 0.293 / 0.776 USD; break-even 11 / 23 / 162 MW) and passes in the
low and central cases once 711's bias is removed (B1: +0.145 / +0.110 / -0.063). At T = 5 s (limit
0.099 USD) nothing passes at 60,000; `1p-published` breaks even at 183-1,253 k a year (30-204 MW).
**R4:** in the low and central cases the largest term is the stock rivet itself (0.122 USD); the central
case has 0.029 USD of room, so the verdict moves if the head die set plus insert costs more than **10,014
USD** (central 6,000; tooling term 0.043 USD a part) or the setup exceeds about 4.8 h a run (central 2 h, 4 runs a year), or the
stock rivet's price at 60,000 exceeds 0.151 USD. In the high case the die (25,000 + 5,000 USD = 0.217 USD
a part) is the largest term and must fall by 0.308 USD, more than all of it: the high case fails on die,
16 h setups and an extra pass together. So the first design concept can be sized for 10 MW a year **if**
its head is made by modifying a stock rivet's die (cost under ~10 k USD) at the stock maker's price.

Routes and inputs (`onepart_inputs.csv`): the head's die set on 714's spread (1,000 / 5,000 / 25,000 USD,
S2 / ours / S1) plus an extra insert or punch for the teeth (114 / 1,000 / 5,000 USD: S15, one heading
die listed at INR 2,500-10,000 on IndiaMART; ours; S2's top); an extra coining pass under the head in
the high case only (120 parts/min at 70 USD/h, ours); low and central form the teeth in the heading
stroke (ours). Setup stays 714's (0.25 / 2 / 16 h a run, S5 / ours / S6, 4 runs a year). The stamped
part, its die, setup and assembly are removed. Bias (711, `research/verdict/bias.py`), named separately
so the sourced tooling is never scaled: **B1** machine + setup x k, k = 0 (no k >= 0 makes cost.py's
lockbolt meet its published price); **B2** every modelled item except tooling x 0.273. A published stock
price is never scaled. Assumptions (ours): the stock rivet's maker sells the modified-head rivet at its
stock price plus its own die and setup (no special premium; S13's "ten times" for low-volume specials is
not used); 60,000 a year in 4 runs is 15,000 a run, under the 25,000-50,000 custom minimums (S8, S14), so
a maker may ask for 1-2 runs, which lowers setup; whether such a head holds and bonds is `sim/`'s question.
No maker publishes the cost of a modified-head die; S15 is a single generic insert, so the die figures
remain the weakest input.

```
One-part routes 1p-shared, 1p-published; modified head in onepart_inputs.csv; limit at 60,000: T = 2 s 0.215, T = 5 s 0.099 USD (robot alone, lockbolt at 1M 0.042)
Bias (711): B1 machine + setup x k, k = 0.000 (floor: no k >= 0 meets the published lockbolt); B2 every item but tooling x s, s = 0.273

(1) Price at 60,000 a year, USD (margin against T = 2 s limit)
route         bias                 low           central              high
new           none      0.517 (-0.302)    0.720 (-0.504)    1.408 (-1.193)
new           B1        0.310 (-0.095)    0.476 (-0.261)    0.873 (-0.658)
new           B2        0.312 (-0.097)    0.488 (-0.273)    0.965 (-0.750)
shared        none      0.401 (-0.186)    0.575 (-0.360)    1.119 (-0.904)
shared        B1        0.194 (+0.021)    0.331 (-0.116)    0.584 (-0.369)
shared        B2        0.196 (+0.019)    0.343 (-0.128)    0.676 (-0.461)
published     none      0.312 (-0.097)    0.468 (-0.253)    0.866 (-0.651)
published     B1        0.255 (-0.039)    0.392 (-0.177)    0.645 (-0.429)
published     B2        0.258 (-0.043)    0.401 (-0.186)    0.693 (-0.478)
1p-shared     none      0.222 (-0.007)    0.293 (-0.078)    0.776 (-0.561)
1p-shared     B1        0.070 (+0.145)    0.105 (+0.110)    0.278 (-0.063)
1p-shared     B2        0.069 (+0.147)    0.114 (+0.101)    0.372 (-0.156)
1p-published  none      0.133 (+0.082)    0.186 (+0.029)    0.523 (-0.308)
1p-published  B1        0.130 (+0.085)    0.165 (+0.050)    0.339 (-0.124)
1p-published  B2        0.131 (+0.084)    0.171 (+0.044)    0.389 (-0.174)

(2) Break-even, T = 2 s, fasteners a year (MW a year)
route         bias                     low               central                  high
new           none           910,729 (148)       1,535,407 (250)       3,658,956 (595)
new           B1               92,324 (15)          151,182 (25)          294,544 (48)
new           B2               95,690 (16)          161,439 (26)          340,184 (55)
shared        none            554,279 (90)       1,089,845 (177)       2,767,832 (450)
shared        B1                52,827 (9)           99,730 (16)          190,280 (31)
shared        B2                53,044 (9)          107,385 (17)          231,875 (38)
published     none            119,223 (19)          207,742 (34)          415,139 (67)
published     B1               80,591 (13)          147,995 (24)          264,937 (43)
published     B2               82,623 (13)          151,593 (25)          283,066 (46)
1p-shared     none             66,390 (11)          139,442 (23)         994,498 (162)
1p-shared     B1                12,526 (2)            24,043 (4)           80,616 (13)
1p-shared     B2            <=10,000 (<=2)            24,432 (4)          116,653 (19)
1p-published  none              13,740 (2)            45,137 (7)          218,457 (35)
1p-published  B1                11,823 (2)            33,859 (6)          118,184 (19)
1p-published  B2                12,357 (2)            37,009 (6)          143,656 (23)

(3) Break-even, T = 5 s, fasteners a year (MW a year)
route         bias                     low               central                  high
new           none           never (never)         never (never)         never (never)
new           B1              302,587 (49)          512,728 (83)       1,025,457 (167)
new           B2              347,791 (57)          593,692 (96)       1,260,189 (205)
shared        none           never (never)         never (never)         never (never)
shared        B1              164,261 (27)          328,523 (53)         652,563 (106)
shared        B2              189,906 (31)          391,763 (64)         856,332 (139)
published     none         1,539,212 (250)       1,995,041 (324)       3,002,202 (488)
published     B1              573,168 (93)         839,358 (136)       1,265,712 (206)
published     B2              536,749 (87)         793,511 (129)       1,252,187 (203)
1p-shared     none           never (never)         never (never)         never (never)
1p-shared     B1                34,008 (6)           65,276 (11)          228,043 (37)
1p-shared     B2                26,680 (4)           76,178 (12)          396,600 (64)
1p-published  none            182,922 (30)          295,331 (48)       1,252,528 (204)
1p-published  B1              176,469 (29)          254,864 (41)          544,998 (89)
1p-published  B2              178,247 (29)          266,213 (43)         691,381 (112)

(4) R4: terms of the best route (1p-published, no bias) at 60,000, USD as sold
term                       low   central      high
machine                  0.000     0.000     0.018
tooling                  0.008     0.043     0.217
setup                    0.003     0.021     0.166
stock rivet              0.122     0.122     0.122
price                    0.133     0.186     0.523
low: largest term stock rivet 0.122; to reach 0.215 it may rise by 0.082 (68% of it)
central: largest term stock rivet 0.122; to reach 0.215 it may rise by 0.029 (24% of it)
high: largest term tooling 0.217; to reach 0.215 it must fall by 0.308 (142% of it)
die set + insert that meets the limit at 60,000 (central, over 3 years): 10,014 USD (central 6,000; tooling term 0.043 USD)
```

## A maker's premium and a sourced head die (716)

```
python3 -I research/cost/premium.py
```

**Answer. The 10 MW pass of `1p-published` (715) survives only if the maker sells the modified-head rivet
at no more than 1.24x its stock price with 715's die (6,000 USD, ours), or 1.56x with the sourced die
(514 USD); no maker publishes what it charges.** R1: Honsel, Gesipa/SFS, Bralo, Stanley (POP Avdel) and
Howmet (Huck) all say they make customer-specific rivets or heads, but none publishes a premium, tooling
charge, minimum or lead time (P1-P5); one Chinese maker customises structural blind rivets at a 50,000
minimum (P6, at or below 60,000 a year). The only sourced premium is 714's S13, "more than ten times" a
standard bolt for a special at low volume. R2: catalogue punch-and-die sets for cold heading cost
**120-400 USD** (D1, D2; India 17-40 USD, D3 and S15), so the head's die set plus teeth insert is read as
**148-514 USD** (ours, from those listings), far under 715's 10,014 USD limit; S1's 5,000-25,000 USD is a
whole tool set for a new part. **`1p-published` central at 60,000 a year:** 1x **0.186 USD (+0.029)** with
715's die, **0.147 (+0.069)** with the sourced die; 1.5x **0.247 (-0.032)** / **0.208 (+0.008)**; 2x
**0.308 (-0.093)** / **0.269 (-0.053)**; 10x (S13) **1.284 (-1.069)**, never breaks even. So the die is no
longer the risk; the premium is: 10 MW passes at 1x and at 1.5x with the sourced die, fails at 2x at any
die cost (break-even 22-28 MW) and at S13's 10x. The largest die at which it passes is 10,014 USD at 1x and
1,567 USD at 1.5x. `1p-shared` fails at every premium (largest 0.79x); the offshore row (S10's 0.087 USD
rivet with the same head die and setup) passes up to 1.74x / 2.19x. The answer rests on one figure no
page gives: the maker's price for its own rivet with a changed head. Until a quote settles it, size the
concept for 10 MW only if the premium is believed under ~1.5x; at 2x it is sized for ~22-28 MW.

Assumptions (ours): the premium multiplies the stock rivet (and on `1p-shared` every per-piece item),
never the die or setup, which are priced on their own; D1's 400 USD "punch & die set" is the modified
head's whole new tooling, plus S15's 114 USD insert for the teeth; S10's 100,000+ band (0.023) is a
placeholder and 0.087 holds above 50,000 (the offshore break-evens at exactly 50,000 are that band's edge);
no bias (711) is applied. Sources in `premium_sources.csv` (P published, Q quoted on a page), read
2026-12-14; no company was contacted.

```
R1-R2: 11 sources in premium_sources.csv (P 5, Q 6); no maker publishes a premium, tooling charge or minimum for a modified head
Limit at 60,000 (T = 2 s, robot alone, lockbolt at 1M): 0.215 USD; no bias; central; head die: 715 6,000 (ours), sourced 514

(1) Price at 60,000 a year, USD (margin), and break-even T = 2 s, fasteners a year (MW)
route         premium     die 715 central          break-even       die sourced          break-even
1p-published  1x           0.186 (+0.029)          45,137 (7)    0.147 (+0.069)          22,863 (4)
1p-published  1.5x         0.247 (-0.032)         84,671 (14)    0.208 (+0.008)          53,533 (9)
1p-published  2x           0.308 (-0.093)        174,363 (28)    0.269 (-0.053)        134,960 (22)
1p-published  10x          1.284 (-1.069)       never (never)    1.245 (-1.030)       never (never)
1p-shared     1x           0.293 (-0.078)        139,442 (23)    0.254 (-0.039)         97,769 (16)
1p-shared     1.5x         0.384 (-0.169)       never (never)    0.344 (-0.129)       never (never)
1p-shared     2x           0.475 (-0.259)       never (never)    0.435 (-0.220)       never (never)
1p-shared     10x          1.924 (-1.709)       never (never)    1.884 (-1.669)       never (never)
1p-offshore   1x           0.151 (+0.064)          34,011 (6)    0.112 (+0.104)          17,690 (3)
1p-offshore   1.5x         0.195 (+0.021)          50,000 (8)    0.155 (+0.060)          23,669 (4)
1p-offshore   2x           0.238 (-0.023)         93,537 (15)    0.199 (+0.017)          50,000 (8)
1p-offshore   10x          0.934 (-0.719)       never (never)    0.895 (-0.679)       never (never)
premiums: 1x none (715), 1.5x ours, 2x ours, 10x S13

(2) 1p-published by head die set + insert, central
 die USD  basis                                   1x        break-even              1.5x        break-even
     148  D2 + S15 low                0.144 (+0.071)        21,219 (3)    0.205 (+0.010)        51,200 (8)
     514  D1 + S15 high               0.147 (+0.069)        22,863 (4)    0.208 (+0.008)        53,533 (9)
   5,000  S1 low (whole tool set)     0.179 (+0.036)        41,295 (7)    0.240 (-0.025)       79,372 (13)
   6,000  715 central (ours)          0.186 (+0.029)        45,137 (7)    0.247 (-0.032)       84,671 (14)
  25,000  S1 high                     0.323 (-0.108)      111,253 (18)    0.384 (-0.169)      172,572 (28)

(3) Where 60,000 a year stops passing (central)
1p-published  largest premium: 1.24x at 715's die, 1.56x at the sourced die
1p-shared     largest premium: 0.57x at 715's die, 0.79x at the sourced die
1p-offshore   largest premium: 1.74x at 715's die, 2.19x at the sourced die
1p-published  largest die set + insert: 10,014 USD at 1x, 1,567 USD at 1.5x, none at 2x (fails at a free die)
```

## Contract makers (R5)

- C&L Rivet (Thomasnet listing, read 2026-12-14): custom cold-headed rivets and specials, production
  "typically starts at 50,000 parts" to over 50 million; takes prototypes and small runs.
- Assembly Magazine, "Solutions for small rivets" (Weitzman): typical minimum for custom rivets 25,000 pieces.
- Today's Machining World, "How it works: cold forming": tool set 5,000-25,000 USD by geometry; economic
  runs from a couple of thousand to 250,000 parts for that maker.
- Fastenal custom manufacturing (brochure), TFG USA, MW Components, Stanley Engineered Fastening (custom
  cold-form specials): make custom cold-headed parts; none publishes a minimum or a tooling price.
- So 60,000 a year is at or above every published minimum: the route exists; the price is the problem.

## Sources

- Q1 Zoro, Howmet/Huck lockbolt collars 3LC-2R8G (10, 250 pk), MGC-F8 (6,000 pk); search-result listings
  (zoro.com refuses direct fetches), read 2026-12-14.
- Q2 Zoro, Huck MGCW-R8U collar (1,800 pk), MGPT-R8-20G pin (1,000 pk).
- Q3 Big Rig World, Huck MGC collar HWC02114, 0.86 USD each at a 75 minimum.
- Q4 Zoro, Huck MGPB-R8-10G pin (250, 1,500 pk), MGPT-R8-10G pin (1,500 pk).
- Q5 Zoro, Howmet Magna-Lok MGL100-B8-8 (25 pk), MGLP-B8-6 (2,000 pk), Value-Clamp VC-MGLP-B8-6 (2,000).
- Q6 rivetsonline.com/pr8222sspi, Huck MGLP-R8-22 all-steel: 100 / 1,000 / 5,000 pcs boxes (page fetched).
- Q7 Zoro, Stanley Engineered Fastening 1/4-in steel structural blind rivet 02221-00819 (1,500 pk).
- Q8 Zoro, Auveco Monobolt 1/4-in steel 12084, 12085 (25 pk).
- M1 SteelOrbis, US domestic wire rod 48.50 USD/cwt (970 USD/nt) FOB mill, 2025-12-23.
- M2 Mysteel, LME aluminium cash average H1 2025 2,538 USD/t; MeltValue / Platts US Midwest premium 2025
  average about 61 c/lb.
- M3 GMK Center, Nucor hot-rolled coil 885 USD/st, 2025-10-28.
- M4 Hatebur seven-station former up to 180 ppm (DirectIndustry); Hyodong HBPF-640SS 82 ppm (Surplus Record);
  bolt headers 20-300 ppm (machinetools.com).
- M5 Today's Machining World, "How it works: cold forming makes fasteners and a lot more": 5,000-25,000 USD.
- M6 finishing.com forum: barrel zinc "0.50 USD a pound" for a medium stamping (a plater's guess).
- M7 latestcost.com zinc plating cost guide: minimum charge 25 / 100 / 350 USD (generic guide; low weight).
