# Bonding through anodising: the target a self-grounding fastener must meet

What a module-to-rail bond is tested for (UL 2703, with UL 467 and UL 3703 where they bear), what it has
to break through, what published data say it takes to break through and stay bonded, how a blind
fastener could do it, and how a later contact model should check it. Read 2026-12-14.

Every figure is **published** (source id `Sxx` from [sources.csv](sources.csv), with its date read
and how it was read) or **ours** (marked, with its basis). Nothing here is simulated or measured.
Standards are paywalled and were not bought: readings of UL 2703, UL 1703, UL 467 and UL 3703 come from
public summaries, listing reports and patents, and are an engineer's, not a lab's. No claim of
compliance is made.

Data: [ul_tests.csv](ul_tests.csv) (R1), [barrier.csv](barrier.csv) (R2),
[contact_data.csv](contact_data.csv) (R3), closed forms in [criterion.py](criterion.py)
(`python research/bonding/criterion.py` prints the worked figures; `criterion_test.py` holds them).

## The answer in one place

| What the bond must do | Value | Kind and basis |
|---|---|---|
| Bonding path resistance, as received and after each conditioning | **≤ 0.1 Ω** at 2 × the module's series fuse rating (40-60 A for 20-30 A fuses) | published: S02 (UL 1703 25.1 text, carried into UL 2703), S15 |
| Conditioning before re-measuring | 200 thermal cycles (-40 to +90 °C); 10 humidity-freeze cycles | published: S02, S04, S05 |
| Fault currents it must carry | 135 % and 200 % of the branch fuse rating for UL 2703 Table 22.1 times (times **not public**); 5,000 A at 240 Vac through the fuse until it clears | published: S01 |
| Design target for initial resistance | **≤ 1 mΩ per bonded interface** (100 × under the limit) | ours: aged bonds rose 57 × (S15), salt fog rose WEEB bonds from sub-mΩ to mΩ (S07) |
| Break-through | each point passes the full coating and embeds **≥ 25 µm into the metal: ≥ 50 µm deep for a 25 µm coating** | ours: coatings 10-25 µm (S10, S11); star washers that only dent failed (S07, S08) |
| Points | **≥ 4 independent points on every anodised face** in the path | ours: closed form gives 1.5 mΩ a stainless point, 0.37 mΩ for four; WEEB measured 0.43-0.59 mΩ (S08) |
| Force | **≥ 150 N on each point while it embeds** (≥ 600 N a face) | ours: closed form needs 88 N (6063-T5) and 102 N (6005-T5); margin ≥ 1.45 × |
| Keeping it | points stay loaded and do not slide over 200 thermal cycles and the uplift loads; micro-slip at a point **< 10 µm** | ours: under-torqued toothed joints failed 5 × sooner in salt mist (S02); slip limit is a placeholder for the later model |
| Materials | stainless (≥ 17 % Cr), aluminium, tin or zinc against aluminium; ≤ 0.6 V galvanic difference | published: S03 (UL 1703 proposal), S09 (UL 2703) |

## R1: the tests a UL 2703 / UL 3703 evaluation applies to a module-to-rail bond

The sequence in published listing reports is: bonding path resistance as received; temperature cycling,
then bonding path resistance; humidity, then bonding path resistance; bonding conductor test, then
bonding path resistance (S05; same list in S04 and section numbers 13, 17, 18, 22 in S04 and the
SunBallast/ISA reports found by search). Full table with currents, durations and conditioning:
[ul_tests.csv](ul_tests.csv).

| Test (UL 2703 clause) | Current / fault | Duration | Pass value | Conditioning before | Source |
|---|---|---|---|---|---|
| Bonding path resistance (13) | 2 × module max series fuse (40 A at 20 A fuse; 50 A dc used in S15) | long enough to read | **≤ 0.1 Ω**, voltage drop read within 12.7 mm of injection | none; repeated after each below | S02, S15, S05 |
| Temperature cycling (17) | none | **200 cycles, -40 to +90 °C**; ramp and dwell **not public** | bonding path ≤ 0.1 Ω after | - | S02, S04 |
| Humidity (18) | none | **10 humidity-freeze cycles**; temperatures and RH **not public** | bonding path ≤ 0.1 Ω after | - | S02, S04 |
| Bonding conductor, 135 % (22.1b a) | 1.35 × branch OCPD (27-40.5 A for 20-30 A) | Table 22.1: **not public** | **not public** (resistance re-measured after, S05) | - | S01 |
| Bonding conductor, 200 % (22.1b a) | 2 × branch OCPD (40-60 A) | Table 22.1: **not public** | **not public** | - | S01 |
| Limited short-circuit (22.1b b) | **5,000 A at 240 Vac** in series with a Listed nonrenewable fuse/breaker of the OCPD rating | until it clears | **not public**; UL 1703 proposal: "shall not crack, break or melt" | - | S01, S02 |
| UL 467 short-time current (lugs and devices marked for a conductor) | 750 A (10 AWG) … 1,530 A (6 AWG) | 4 s (≤ 8 AWG), 6 s (6-2 AWG) | no crack, break or melt | - | S02 |
| Mechanical load (21) | 1.5 × design load | ≥ 30 min | no damaging deformation | whether bonding is re-measured after: **not public** | S04 |
| Corrosion of bonding metals | salt spray 5 % NaCl beside a G90 reference until either corrodes (CO2/SO2 now optional) | until corrosion | no worse than G90 (0.015 mm Zn); **≤ 0.6 V** between dissimilar metals | - | S09 |
| UL 3703 bonding strap flexing (52, new) | none | ≥ 7,300 rotation cycles (~20 years) | no strand breakage | straps across moving joints only | S24 |

The 135 %/200 % and limited short-circuit tests apply where the bond relies on **surfaces with
anodisation or paint** (S01), which is our case. UL 3703 otherwise refers to UL 2703 for bonding (S24);
nothing public says it adds a module-to-rail bonding test. UL 1703 ran salt spray only for steel
frames (S02); continuous salt mist is far harsher than the field and failed most bonds in weeks (S02).

**Not public:** Table 22.1 times; pass criteria after the 135 %/200 % and short-circuit tests; ramp,
dwell and humidity values of sections 17-18; whether bonding is re-measured after mechanical load;
the fuse let-through I²t that sets the short-circuit energy.

## R2: the barrier

| Layer | Thickness | Electrical | Source |
|---|---|---|---|
| Clear anodising, Class II (AA-M10C22**A31**) | 10-18 µm | - | S10 |
| Clear anodising, Class I (AA-M10C22**A41**) | ≥ 18 µm | - | S10 |
| Anodised aluminium racking parts (Canadian Solar coastal minimum, AA20) | ≥ 20 µm | - | S11 |
| Module frames, by maker | **not stated** in the five manuals read (Canadian Solar, LONGi, JA, Silfab, AIKO): all say "anodised" and "penetrate the oxide film" | - | S11, S21, S22 |
| Sulfuric acid anodic film | - | breakdown **37 V/µm** (d.c.-formed), 25 V/µm (a.c.); ~400 V at 8 µm, ~800 V at 26 µm; 4 × 10¹⁵ Ω cm dry | S06 |
| Defect-free 50 µm anodic layer | - | 2,000 V (40 V/µm), "defect limited, unpredictable" | S18 |
| G90 galvanised (UL 2703 reference) | 15 µm average Zn (S09); ~20 µm a side (S14) | zinc conducts | S09, S14 |
| Zn-Al-Mg ZM310 / ZM430 / ZM620 | 25 / 35 / 50 µm a side; ZM310 "most used in solar" | conducts | S13, S31 |
| Batch hot-dip HDZ55 | ≥ 76 µm | conducts | S11 |
| Paint or powder coat on rails | **not found** | - | - |

What it means: a 10-25 µm anodic film withstands roughly 300-900 V (ours: S06's 25-37 V/µm), far
above any bonding test voltage (a few volts at 40-60 A; 240 Vac in the short-circuit test): **the
oxide must be removed mechanically, never broken down electrically**. The rail side is different:
zinc and Zn-Al-Mg coatings conduct, so the rail needs contact force, not penetration. We design for a
25 µm frame coating (ours: the thickest class found, since the Solar ABCs study notes anodising
"can vary markedly", S02).

## R3: what breaks through, and the criterion

Published data (rows in [contact_data.csv](contact_data.csv)):

- **Perpendicular teeth that embed beat teeth that scrape.** Star-washer teeth "act like springs" and
  only scrape, "too weak to break through an anodized surface"; the tooth height can be chosen to punch
  through a specified anodising thickness (S16). Microscopy: WEEB teeth embed deeply, star washers make
  "minor surface depressions" (S07, S08).
- **Resistance.** After a UL 467 6 AWG short-time current on coated steel: WEEB 0.59 mΩ vs star washer
  0.82 mΩ; with oxide inhibitors 0.55 / 0.43 mΩ vs 3.55 / 8.22 mΩ; 2 of 3 star washers with one
  inhibitor fused open (S08). On anodised aluminium the WEEB resistance fell after the current and the
  star washer's rose (chart to 400 µΩ, S07).
- **Ageing.** 1,000 h ASTM B117 on anodised aluminium: WEEB rose steadily without failing, a star
  washer lost continuity from 750 h (chart to 8,000 µΩ, S07). UL's ageing study: all methods stayed
  < 0.05 Ω over 20 weeks at 85 °C / 85 % RH; most failed (> 10 Ω) within weeks in continuous 3 % salt
  mist; toothed washers lasted longest; **under-torqued toothed joints failed 5 × sooner** (S02).
  A serrated grounding clip went 0.2 → 11.4 mΩ through humidity-freeze (57 ×) and stayed at
  2.4 → 2.3 mΩ through thermal cycling (S15).
- **Force used in practice.** WEEB washers are set by 1/4 in bolts at 13.5 N m and 5/16 in bolts at
  16.3 N m "until the teeth are completely embedded", on frame walls ≥ 1.5 mm (S19, S20): about
  **10 kN of preload** (ours: F = T / (K d), K = 0.2).
- **Not found:** any public curve of contact resistance against force or penetration depth through a
  thick anodic film, or the WEEB tooth count and height.

**Criterion (ours).** For each anodised face in the path, a bonding feature must, when set:

1. push **≥ 4 separate points** through the whole coating and **≥ 25 µm into the aluminium** (≥ 50 µm
   total depth for the 25 µm design coating);
2. load each point with **≥ 150 N** while it embeds (≥ 600 N a face), keep every point loaded after
   setting, and keep its micro-slip **< 10 µm** through 200 cycles of -40/+90 °C and the uplift loads
   (1,216-1,621 N a fastener, program figures);
3. give **≤ 1 mΩ** for the interface as set, so that rises like the 57 × seen in humidity-freeze (S15) leave
   it far under 0.1 Ω;
4. use stainless (≥ 17 % Cr), aluminium, tin or zinc on aluminium (S03), and stay ≤ 0.6 V from what it
   touches (S09);
5. carry 2 × the fuse rating, and survive 5,000 A through the fuse by welding rather than opening
   (WEEB teeth carried 1,530 A for 6 s, S07/S08; star washers fused open).

Basis and margins, from [criterion.py](criterion.py):

| Quantity | Value | Basis | Margin |
|---|---|---|---|
| Force to push a 136° pyramid 50 µm through 25 µm of oxide, 6063-T5 / 6005-T5 | 88 N / 102 N | ours: Meyer hardness HB 60 / 90 (S12) on the projected area; oxide hardness 4 GPa assumed (no source read) | 150 N is 1.45 × on 6005-T5, 1.7 × on 6063-T5 |
| One point, stainless tooth, flanks in metal below the coating | 1.5 mΩ | ours: Holm constriction ρ/(4a) each side, ρ 304 = 0.72 µΩ m (handbook, not read), ρ 6063 = 0.033 µΩ m (S33) | - |
| Four points in parallel | 0.37 mΩ | as above | 2.7 × under the 1 mΩ target; 270 × under 0.1 Ω |
| Published WEEB bond | 0.43-0.59 mΩ | S08 | the closed form is 15-60 % low: read as its accuracy |
| WEEB set force against our 600 N a face | ~10 kN | ours from S19/S20 torques | the published reference sits ~17 × above our floor |
| Tooth stopping inside the coating | no conduction | S06: 300-900 V to break 10-25 µm | - |

## R4: how a blind fastener could bond

In a module-to-rail joint set from one side, the head sits on the frame flange (anodised top face),
the body passes the frame hole and the rail hole, and the blind end bears on the rail's far side
(zinc). The frame's under-face rests on the rail's top face.

| Mechanism | Faces it touches | Breaks the oxide? (published) | Risks |
|---|---|---|---|
| Teeth or ribs under the head, perpendicular to it | frame top (anodised) | **Yes, if they embed**: WEEB data (S07, S08, S16); IronRidge's toothed T-bolt and washer pierce anodised frame and rail (S17). Scraping knurls: no (S16) | needs ≥ 600 N a face while setting; a rivet's residual clamp is unknown (task 700); SS on Al 0.40 V (S25) |
| Body that swells into the hole wall | frame and rail hole walls | **Unknown**: whether frame holes are punched before or after anodising is not published; a thread-forming SS screw cutting into aluminium "forms an air-tight connection" (S16) and stayed < 0.05 Ω in damp heat (S02) | if the hole wall is anodised, no data; slotted 10 × 7 mm frame holes give little wall contact |
| Bulb or collar bearing on the rail far side | rail underside (zinc) | **No oxide to break**: zinc conducts; needs force only | SS on zinc 0.70-0.75 V exceeds UL's 0.6 V (S09, S25); Al or zinc-coated bodies 0.30-0.35 V; cut zinc exposes steel |
| Piercing collar (lockbolt-type) | collar side face | **Plausible**: high swage clamp, like a bolted WEEB joint; Nextracker calls its swaged fasteners "self-grounding" (S23), mechanism **not published** (no patent found) | collar side is the rail underside on most layouts: zinc, so piercing is not needed there |
| Galling during setting | hole walls, head face | **No data**; scraping alone is "too weak" for anodising (S16) | unrepeatable |
| Separate toothed washer | frame top | yes (WEEB; GameChange's rivets with a star washer, S28) | the extra part the owner rules out; the WEEB patent already covers rivets and a slotted tubular body (S16): check freedom to operate |

The frame-to-rail face itself carries no current (anodised on the frame side), so the path is head →
body → rail: **the head side is the hard interface**. Galvanic risks from S25: stainless-aluminium
0.40 V (listed WEEBs survive it, S07), aluminium-zinc 0.30-0.35 V, stainless-zinc 0.70-0.75 V (above
UL's 0.6 V, S09), so a stainless body bearing on zinc is the pairing to avoid or test. Under-loaded
teeth corrode faster (S02), so loss of clamp in the rivet is a bonding risk as well as a strength risk.

## R5: how a contact model should check it

A later finite-element contact model must produce, for each point, at the end of setting and after
spring-back:

1. plastic penetration depth below the coating, and its spread across points (criterion 1);
2. normal force on the point and contact pressure, during and after setting (criterion 2);
3. bare-metal contact area on the flanks below the coating, to turn into resistance with Holm's
   constriction R = (ρ₁ + ρ₂) / (4a) and parallel points (criterion 3);
4. the sliding distance of each point during setting (a scraping credit, if any);
5. the micro-slip amplitude under 200 cycles of -40/+90 °C and the uplift loads. The aluminium-steel
   expansion mismatch alone, 11 × 10⁻⁶ /K over 130 K and 790-1,400 mm between fasteners, is
   **1.1-2.0 mm** (ours, arithmetic), which the joint must take in bending, not at the teeth;
6. the equivalent plastic strain under the oxide (where the brittle film cracks).

Check it first against:

| Check | Expected | Basis |
|---|---|---|
| Rigid 136° pyramid into elastic-plastic 6063-T5, no coating | F = H × 24.5 h² (≈ 36 N at 50 µm with HB 60) | Meyer/Tabor closed form, `criterion.py` |
| Electric solve across one circular spot | R = ρ/(2a) for like metals | Holm, `criterion.py` |
| Four stainless points through 25 µm into 6063 | 0.37 mΩ closed form; 0.43-0.59 mΩ published | S08 |
| WEEB set by a 1/4 in bolt at 13.5 N m | teeth fully embedded | S20 |

The limited short-circuit (5,000 A for the fuse's clearing time) cannot be judged by a contact model:
at 1,250 A a point and ~1.5 mΩ, each point would see ~1.9 V, which melts aluminium spots (ours; the
melting voltage of contacts is a Holm textbook value, not confirmed this run). Treat it as a lab test
and match the WEEB's point count and size until then.

## R7: steel frames and whether a fastener may be the bonding means

**Steel frames.** Origami's galvanised steel frame passed equipotential-bonding continuity before and
after IEC 61701 salt mist, and Origami says steel racking lets the frame form a code-accepted ground
without per-module hardware; Nextpower's NX CoreFrame uses Magnelis (Zn-Mg) (S30, search summaries).
For our fastener the frame then behaves like the rail: the coating conducts, so **force replaces
penetration**, and teeth sized to go 50 µm into aluminium would cut through a 20-25 µm zinc layer
into harder steel (ours). Steel-on-steel removes the aluminium galvanic pair; stainless on zinc remains
the pairing to avoid. A design for both frames needs points that bite aluminium oxide but stop in
zinc, or a separate check for each.

**Code.** NEC 2020 690.43(A): devices that secure and bond module frames "must be listed, labeled, and
identified for bonding" (S27); the 2026 first revision would add "for the specific PV modules" (S32,
search summary). So a fastener may be the bonding means once it is listed (UL 2703, or UL 3703 on
trackers). A UL 467-only device leaves the outdoor suitability to the contractor and AHJ (S26).
Fasteners that bond today: Nextracker NX Horizon "self-grounding, electric tool-actuated fasteners",
UL 2703 / UL 3703 (S23); GameChange rivets, UL 2703 bonding (S28; with a star washer per the org's
library); Solar FlexRack "direct bolt to vertical rails (bonded connection)", UL 2703 issue 2 (S29);
WEEB washers UL 467 / 2703 (S07).

## What is missing and how sure this is

- The UL 2703 text itself: Table 22.1 times and the pass criteria of section 22 are not public.
- Frame anodising thickness by maker: none of five manuals states it; a module maker's drawing or a
  cross-section of a frame would settle it.
- Whether frame and rail holes are punched before or after coating (decides the hole-wall route).
- Contact resistance against force or depth through thick anodic films: no public curve found; the
  criterion rests on one closed form, checked against one published product (WEEB), and its force
  margin is ours.
- The oxide hardness (4 GPa) and stainless resistivity in `criterion.py` are handbook-type values
  not read from a source this run; the 10 µm slip and 1 mΩ targets are ours.
