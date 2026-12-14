# Catalogue: can a stock blind rivet with one cheap added part beat the lockbolt at 10 MW a year?

A screen of catalogue 1/4-in structural blind rivets (`rivets.csv`) and single added parts on stock or shared
tooling (`parts.csv`, prices in `prices.csv`). Each pair is tested against the price a fastener must beat
(`research/cost`, 707), the uplift it must hold (library `mechanisms-and-fastening`: 1,621 N at the 790 /
1,400 mm span), bonding (702), capture (704), the galvanic limit (702) and envelope E2 (697). Research of
2026-12-14 (task 709). Each figure is **published** (source `[Sn]` in `sources.csv`, with date read),
**derived** (computed by the script) or **ours** (an estimate, marked so in the CSVs with its basis). Holding is
**first-order**: closed forms and published pull-out values, no finite elements (700's method comes later).
No figure here is a lab's finding or a listing.

```
python3 -I research/catalogue/catalogue.py
```

## Answer

**No pair passes all of price, holding, bonding and capture (0 of 30).** Price is not what stops it. A stock
Magna-Lok-class rivet costs about 0.12 USD at 60,000. Add a stock zinc external-tooth washer (0.026 USD) and
the pair costs 0.148-0.152 USD. A robot-set pair still saves against a lockbolt bought at volume up to a set
time of **3.6-3.7 s**: the margin is +0.025 to +0.029 USD at the 3 s a fed rivet head takes. Set by a crew,
no pair saves: at T = 5 s that would take about **28 million a year**. Two gates fail for every pair.
**Holding:** the only published pull-out of a 1/4-in blind rivet from thin aluminium (DIBt ETA-13/0255,
characteristic, round holes ≤ 6.6 mm, Rm ≥ 165 MPa) is 1.02-1.07 kN. That is a margin of **0.66** at
1,621 N (0.88 at the 400 mm span's 1,216 N). On a steel plate it is 0.72 (G-Bulb, 1.17 kN). The closed form
passes the bulbing rivets at 1.69 and the stamped lip clip at 1.40, but it is not conservative against these
published values. **Capture:** a 6.43 mm body in the 7.0 mm slot leaves **0.3 mm** of the 3.7 mm lateral
capture a vision robot needs. A part on the rivet's axis cannot add any, because the slot leaves 0.3 mm of wall
around the body. Along the slot it has 1.8 mm (needs 1.4).

The bound for the program: at 10 MW a year no catalogue blind fastener is shown to beat the lockbolt. The
price gate is open only to a robot at ≤ 3.6 s. Holding needs published or tested pull-out over the 7 x 10
slot of ≥ 1,621 N, and no maker publishes one; volume does not change that. Capture must come from the robot,
for example a drift on the tool. The nearest candidate family is a steel bulbing rivet (Magna-Bulb /
Avibulb XT class, 12 mm bulb ours) with a stock zinc external-tooth washer between frame and rail. It passes
price (+0.025 USD at 3 s), bonding (first-order), galvanic (0.35 V) and fit (2-3 grip codes). It would still
not be new. It is GameChange's 2016 rivet with a star washer (703: P04, firmly public, B + T + S with an extra
part), so even a passing catalogue pair gives no claimable difference over the prior art.

## Output

```
Rivets (rivets.csv): price at 60,000 a year from published packs at cost.py's slopes
rivet         hole mm     grip mm blind d tens kN pub kN  USD@60k slot share 7.0 in range
ml_al       6.63-6.91   2.03-9.53     9.5    3.96      -    0.122       0.69           no
ml_st       6.63-6.91   2.03-9.53     9.5    8.23      -    0.126       0.69           no
mb_st       6.63-6.91     1.5-6.8    12.0    8.45      -    0.126       1.00           no
mono_st     6.60-6.99   2.03-9.53     9.5   10.45      -    0.175       0.69           no
avb_st        6.6-7.0     1.5-9.0    12.0    6.80      -    0.126       1.00          yes
gb_st         6.4-6.8     1.5-6.2    12.0    1.17   1.17    0.126       1.00           no

Added parts (parts.csv): price at 60,000 a year
none       0.000  no added part
etlw       0.026  stock external-tooth lock washer 1/4 in between frame and rail
uclip      0.041  stock U-clip on the flange lip (Tinnerman-style)
lipclip    0.289  stamped tooth lip clip on the flange lip (707's stamping basis)
cap        0.007  stock tapered plastic cap on the rivet tip (nose cap)

Largest part price P that still saves, USD, central (cost.py)
                 robot 2s 1M    robot 2s 60k     robot 5s 1M    robot 5s 60k      crew 2s 1M     crew 2s 60k      crew 5s 1M     crew 5s 60k
P max                  0.215           0.283           0.099           0.167           0.086           0.154           0.053           0.121

Price: margin = P max - pair price, USD (lockbolt at 1M / at 60k)
pair                price  Tr s  Tc s   r2s 1M  r2s 60k   r5s 1M  r5s 60k   c2s 1M  c2s 60k   c5s 1M  c5s 60k   T* s
ml_al + none        0.122   3.0   5.0   +0.093   +0.161   -0.023   +0.045   -0.036   +0.032   -0.069   -0.001    4.4
ml_al + etlw        0.148   3.0   5.0   +0.067   +0.135   -0.049   +0.019   -0.062   +0.006   -0.095   -0.027    3.7
ml_al + uclip       0.163   3.0   5.0   +0.052   +0.120   -0.064   +0.004   -0.077   -0.009   -0.110   -0.042    3.4
ml_al + lipclip     0.411   3.0   5.0   -0.196   -0.128   -0.312   -0.244   -0.325   -0.257   -0.358   -0.290    0.0
ml_al + cap         0.129   3.0   5.0   +0.086   +0.154   -0.030   +0.038   -0.043   +0.025   -0.076   -0.008    4.2
ml_st + none        0.126   3.0   5.0   +0.089   +0.157   -0.027   +0.041   -0.040   +0.028   -0.073   -0.005    4.3
ml_st + etlw        0.152   3.0   5.0   +0.064   +0.131   -0.053   +0.015   -0.066   +0.002   -0.099   -0.031    3.6
ml_st + uclip       0.166   3.0   5.0   +0.049   +0.116   -0.067   +0.000   -0.081   -0.013   -0.113   -0.046    3.3
ml_st + lipclip     0.415   3.0   5.0   -0.200   -0.132   -0.316   -0.248   -0.329   -0.261   -0.362   -0.294    0.0
ml_st + cap         0.132   3.0   5.0   +0.083   +0.150   -0.033   +0.034   -0.047   +0.021   -0.079   -0.012    4.1
mb_st + none        0.126   3.0   5.0   +0.089   +0.157   -0.027   +0.041   -0.040   +0.028   -0.073   -0.005    4.3
mb_st + etlw        0.152   3.0   5.0   +0.064   +0.131   -0.053   +0.015   -0.066   +0.002   -0.099   -0.031    3.6
mb_st + uclip       0.166   3.0   5.0   +0.049   +0.116   -0.067   +0.000   -0.081   -0.013   -0.113   -0.046    3.3
mb_st + lipclip     0.415   3.0   5.0   -0.200   -0.132   -0.316   -0.248   -0.329   -0.261   -0.362   -0.294    0.0
mb_st + cap         0.132   3.0   5.0   +0.083   +0.150   -0.033   +0.034   -0.047   +0.021   -0.079   -0.012    4.1
mono_st + none      0.175   3.0   5.0   +0.040   +0.108   -0.076   -0.008   -0.089   -0.021   -0.122   -0.054    3.0
mono_st + etlw      0.201   3.0   5.0   +0.014   +0.082   -0.102   -0.034   -0.115   -0.047   -0.148   -0.080    2.4
mono_st + uclip     0.216   3.0   5.0   -0.000   +0.067   -0.117   -0.049   -0.130   -0.062   -0.163   -0.095    2.0
mono_st + lipclip   0.464   3.0   5.0   -0.249   -0.181   -0.365   -0.297   -0.378   -0.310   -0.411   -0.343    0.0
mono_st + cap       0.182   3.0   5.0   +0.034   +0.101   -0.083   -0.015   -0.096   -0.028   -0.129   -0.061    2.9
avb_st + none       0.126   3.0   5.0   +0.089   +0.157   -0.027   +0.041   -0.040   +0.028   -0.073   -0.005    4.3
avb_st + etlw       0.152   3.0   5.0   +0.064   +0.131   -0.053   +0.015   -0.066   +0.002   -0.099   -0.031    3.6
avb_st + uclip      0.166   3.0   5.0   +0.049   +0.116   -0.067   +0.000   -0.081   -0.013   -0.113   -0.046    3.3
avb_st + lipclip    0.415   3.0   5.0   -0.200   -0.132   -0.316   -0.248   -0.329   -0.261   -0.362   -0.294    0.0
avb_st + cap        0.132   3.0   5.0   +0.083   +0.150   -0.033   +0.034   -0.047   +0.021   -0.079   -0.012    4.1
gb_st + none        0.126   3.0   5.0   +0.089   +0.157   -0.027   +0.041   -0.040   +0.028   -0.073   -0.005    4.3
gb_st + etlw        0.152   3.0   5.0   +0.064   +0.131   -0.053   +0.015   -0.066   +0.002   -0.099   -0.031    3.6
gb_st + uclip       0.166   3.0   5.0   +0.049   +0.116   -0.067   +0.000   -0.081   -0.013   -0.113   -0.046    3.3
gb_st + lipclip     0.415   3.0   5.0   -0.200   -0.132   -0.316   -0.248   -0.329   -0.261   -0.362   -0.294    0.0
gb_st + cap         0.132   3.0   5.0   +0.083   +0.150   -0.033   +0.034   -0.047   +0.021   -0.079   -0.012    4.1

Gates: price (robot at its set time, lockbolt at 1M), holding margin against 1,621 N
(closed form, flange 1.5 / 2.0 mm; published pull-out), bonding,
capture (lateral / along mm),
galvanic (V), fit to E2
pair                 price hold 1.5 hold 2.0 hold pub  bond    capture  galv           fit  all
ml_al + none        +0.054     0.92     1.22     0.66    no   0.3/1.8   0.30           yes   no
ml_al + etlw        +0.029     0.92     1.22     0.66   yes   0.3/1.8   0.35           yes   no
ml_al + uclip       +0.014     0.50     0.50     0.72    no   0.3/1.8   0.35           yes   no
ml_al + lipclip     -0.235     1.40     1.40     0.72   yes   0.3/1.8   0.35            no   no
ml_al + cap         +0.048     0.92     1.22     0.66    no   0.3/1.8   0.30           yes   no
ml_st + none        +0.051     0.92     1.22     0.66    no   0.3/1.8   0.35           yes   no
ml_st + etlw        +0.025     0.92     1.22     0.66   yes   0.3/1.8   0.35           yes   no
ml_st + uclip       +0.010     0.50     0.50     0.72    no   0.3/1.8   0.35           yes   no
ml_st + lipclip     -0.238     1.40     1.40     0.72   yes   0.3/1.8   0.35            no   no
ml_st + cap         +0.044     0.92     1.22     0.66    no   0.3/1.8   0.35           yes   no
mb_st + none        +0.051     1.69     2.25     0.66    no   0.3/1.8   0.35 yes (3 grips)   no
mb_st + etlw        +0.025     1.69     2.25     0.66   yes   0.3/1.8   0.35 yes (3 grips)   no
mb_st + uclip       +0.010     0.50     0.50     0.72    no   0.3/1.8   0.35            no   no
mb_st + lipclip     -0.238     1.40     1.40     0.72   yes   0.3/1.8   0.35            no   no
mb_st + cap         +0.044     1.69     2.25     0.66    no   0.3/1.8   0.35 yes (3 grips)   no
mono_st + none      +0.002     0.92     1.22     0.66    no   0.3/1.8   0.35           yes   no
mono_st + etlw      -0.024     0.92     1.22     0.66   yes   0.3/1.8   0.35           yes   no
mono_st + uclip     -0.039     0.50     0.50     0.72    no   0.3/1.8   0.35           yes   no
mono_st + lipclip   -0.287     1.40     1.40     0.72   yes   0.3/1.8   0.35            no   no
mono_st + cap       -0.005     0.92     1.22     0.66    no   0.3/1.8   0.35           yes   no
avb_st + none       +0.051     1.69     2.25     0.66    no   0.3/1.8   0.35 yes (2 grips)   no
avb_st + etlw       +0.025     1.69     2.25     0.66   yes   0.3/1.8   0.35 yes (2 grips)   no
avb_st + uclip      +0.010     0.50     0.50     0.72    no   0.3/1.8   0.35 yes (2 grips)   no
avb_st + lipclip    -0.238     1.40     1.40     0.72   yes   0.3/1.8   0.35            no   no
avb_st + cap        +0.044     1.69     2.25     0.66    no   0.3/1.8   0.35 yes (2 grips)   no
gb_st + none        +0.051     0.72     0.72     0.66    no   0.3/1.8   0.35 yes (2 grips)   no
gb_st + etlw        +0.025     0.72     0.72     0.66   yes   0.3/1.8   0.35            no   no
gb_st + uclip       +0.010     0.50     0.50     0.72    no   0.3/1.8   0.35            no   no
gb_st + lipclip     -0.238     0.72     0.72     0.72   yes   0.3/1.8   0.35            no   no
gb_st + cap         +0.044     0.72     0.72     0.66    no   0.3/1.8   0.35 yes (2 grips)   no

Pairs passing every gate: 0 of 30
  pass price     21
  pass holding    0
  pass bonding   12
  pass capture    0
  pass galvanic  30
  pass fit       21

Bounds
best published holding margin on the aluminium flange: 0.66 at 1,621 N; 0.88 at the 400 mm span (1,216 N)
best published holding margin on a steel plate: 0.72 at 1,621 N; 0.96 at the 400 mm span (1,216 N)
blind-side bearing needed over the slot, closed form, 1.5 mm: 9.7 mm (circle); lateral capture of any pair 0.3 of 3.7 mm
cheapest bonding pair ml_al + etlw: 0.148 USD, saves by robot up to T = 3.7 s; by crew at T = 5 s it needs 28,054,526 a year
cheapest pair holding by closed form and bonding mb_st + etlw: 0.152 USD, saves by robot up to T = 3.6 s; meets robot T = 3 s at 60,000 a year
```

Columns: `Tr` / `Tc` are the set times by robot and crew. `r2s 1M` is the margin by robot at T = 2 s against
the lockbolt at 1,000,000 a year (0.042 USD); `60k` is against the lockbolt at 60,000 (0.110 USD). `T*` is the
largest robot set time at which the pair still saves against the volume lockbolt. `hold 1.5` / `2.0` is the
closed-form margin in a 1.5 / 2.0 mm flange; `hold pub` is the published pull-out over 1,621 N. `capture` is
lateral / along in mm (needs 3.7 / 1.4); `galv` is the largest anodic-index difference to the frame or rail
(limit 0.6 V). `slot share` is the share of the blind head's perimeter that bears around the 7 x 10 slot.

## R1: the rivets

| id | Rivet | Hole / grip (mm) | Blind side (mm) | Material, finish | Shear / tensile min (kN) | Pull-out in thin Al | Tool; set time | Price at 60,000 |
|---|---|---|---|---|---|---|---|---|
| ml_al | Huck Magna-Lok MGLP-B8-6 | 6.63-6.91 / 2.03-9.53 [S1] | 9.5 ours (not published) | aluminium, plain | 5.78 / 3.96 [S1] | none published | BV4500 battery or 2025, nose 99-3305 [S1]; robot 3.0 s (library, E 2.5-4.5), crew 5 s ours | 0.122 (Zoro 2000 pack, cost.py fit) |
| ml_st | Huck Magna-Lok MGLP-R8-6 | as ml_al [S1] | 9.5 ours | steel, zinc (ours) | 11.12 / 8.23 [S1] | none | as ml_al | 0.126, proxy: Stanley 1/4 steel structural, 1500 pack (bound, ours) |
| mb_st | Huck Magna-Bulb MBP-R8-M2/M3/M5 | 6.63-6.91 / 1.5-6.8 in 2 mm codes [S2] | 12 ours ("wide bulb", no figure) | steel, zinc (ours) | 11.56 / 8.45 [S2] | none | as ml_al [S2] | 0.126 proxy |
| mono_st | Avdel Monobolt 2771 02771-00817 | 6.60-6.99 / 2.03-9.53 [S3] | 9.5 ours | 10B21 steel, zinc + trivalent + top seal [S3] | 10.45 / 10.45 (unlabelled columns, lower taken) [S3] | none | tool not read; as ml_al | 0.175 (Auveco 25 pack, fit) |
| avb_st | Avdel Avibulb XT 6.4 0BN01-00816/-00820 | 6.6-7.0 / 1.5-9.0 [S4] | 12 ours ("large footprint") | steel, zinc (ours) | 11.1 / 6.8 typical [S4] | none | tool not read; as ml_al | 0.126 proxy |
| gb_st | Gesipa G-Bulb 6.4 steel | ≤ 6.8 [S5] / 1.5-6.2 ours | 12 ours | carbon steel, zinc [S5] | joint 4.03 / 1.17 characteristic [S5] | 1.17 kN in steel sheet ≥ 1.21 mm [S5] | GAV HF fed head (library) | 0.126 proxy |

Published pull-out in thin aluminium (`pullout.csv`, [S5], characteristic, hole ≤ 6.5-6.6): SolarGrip 6.4
1.07 kN (Rm ≥ 165) / 1.34 (Rm ≥ 215); Bulb-Tite 6.3 1.02 / 1.33. These values plateau from t ≈ 1.0-1.2 mm on,
so a thicker flange does not raise them. Magna-Lok, Magna-Bulb, Monobolt and Avibulb publish no pull-out and
no blind-side diameter. Their "tensile" is the rivet's own strength, 4-10 kN, and says nothing about the
joint. Only Avibulb XT's hole range reaches the slot's 7.0 mm width. No rivet's range covers the 10 mm
length.

## R2: holding, first-order

- **Pull-over:** ADM's form P = C t D' Ftu with C = 1. D' is the part of the bearing diameter that lies over
  metal around the 7 x 10 slot (`slot_fraction`). 6063-T5 Ftu = 152 MPa (ADM minimum; ours, not re-read). A
  bearing of 9.7 mm reaches 1,621 N at 1.5 mm. A 9.5 mm head bears on 69 % of its perimeter: 0.92 at 1.5 mm,
  1.22 at 2.0 mm. A 12 mm bulb clears the slot: 1.69 / 2.25.
- **Bearing:** 2 Ftu d t = 2.9 kN at 1.5 mm, never governing. **Rivet:** published minimum tensile.
- **Plate on the blind side** (U-clip, lip clip): plastic moment w t² Fy / 4 against F L / 4 over the 10 mm
  slot. The stock U-clip (0.8 mm spring steel, ours) gives 0.50. The 2.0 mm S355 lip clip gives 1.40.
- **Check against published data:** the closed form gives ≥ 1.98 kN where ETA-13/0255 gives 1.02-1.07 kN
  (t 1.2 mm, Rm 165, D ≥ 10 mm), so it over-predicts by ≥ 1.85x. A pair passes holding only if the closed form
  **and** the published value both reach 1,621 N. None does.

## R3: the added parts

| id | Part | Does | Material vs 0.6 V | Price at 60,000 |
|---|---|---|---|---|
| etlw | stock 1/4 in external-tooth lock washer between frame and rail | bonding: ~9 teeth a face (ours), set under the rivet's set load (several kN, ours, so ≥ 150 N a tooth); teeth at r ≈ 6 land beyond the slot | zinc-plated steel, 0.35 V | 0.026 (Zoro 1000 / Fastener Superstore 10,000 [S6], fit) |
| uclip | stock U-clip on the flange lip | blind-side plate with a round hole; no teeth; too thin to span the slot (0.50) | zinc spring steel | 0.041 (Zoro 2000 [S7], blind slope, ours) |
| lipclip | stamped tooth lip clip (library 283's plate + 4 teeth a face) | blind-side plate (1.40) and bonding, but +4.0 mm of grip takes it out of E2 / one grip code; no catalogue tooling | zinc-flake S355 (no stainless: 702) | 0.289 (707's stamped part at 60,000, central) |
| cap | stock tapered plastic cap on the rivet tip | intended lead-in; adds no lateral capture: its tip is wider than the 3.4 mm overlap of a slot and hole 3.7 mm apart | polyethylene | 0.007 (bound, ours) |

Stainless bonding washers (WEEB, 304) are left out: stainless on zinc is 0.70-0.75 V, over 0.6 V (702).

## R6: set by a person (SHOULD)

Yes, for the rivet + washer pair, with a battery tool sold for 1/4-in structural rivets (Huck BV4500, 2.5 kg,
1,500-2,500 sets a charge; library). A light cordless tool for 1/4-in break-stem rivets is not rated for
structural steel rivets (ours). Steps a module (four joints, ours):

| | Lockbolt today | Rivet + washer |
|---|---|---|
| Before the module | none | 4 washers on the rail holes |
| Access | above (pin) and below (collar): two sides | below only |
| Each joint | pin in, collar on, swage | rivet in, pull trigger |
| Actions | 12, two-sided | 12, one-sided |
| Inspection | swage gauge or visual | visual: pintail breaks flush (Magna-Bulb [S2]) |

The crew saves the second side. The price still fails (above), and holding and capture fail as for the robot.

## Assumptions and limits

- Blind-side diameters are not published for any rivet here: 9.5 mm (locked sleeve) and 12 mm (bulbing) are
  ours. The verdict does not depend on them, because the published pull-out decides holding.
- Rivets with no public price use the 1/4-in steel structural proxy (0.126 USD). The cheapest documented
  (Magna-Lok aluminium, 0.122) bounds them from below, so a price fail is not an artefact.
- Set times: robot 3.0 s (library: fed head start to start, 2.5-4.5 E; GAV HF 2 s theoretical); crew 5 s ours.
- Bonding is per 702's criterion with the tooth count and force marked ours; no bonding test is claimed.
- What would settle holding: a coupon pull-out (rail, real flange, 7 x 10 slot) of a bulbing steel rivet,
  as library 282/283 already proposed.
