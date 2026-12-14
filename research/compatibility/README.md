# Compatibility: the module frames and tracker rails a blind fastener must fit

What a new self-aligning, self-grounding blind fastener must fit in US utility-scale solar today:
the module frames (by maker and format), the tracker makers' module rails, how each pairing is
fastened and bonded now, and what share of the market three candidate fastener envelopes would
cover. Data: `modules.csv`, `trackers.csv`, `envelopes.csv`. Script (standard library only):
`python3 -I research/compatibility/coverage.py`. Research of 2026-12-14 (task 697); First
Solar's share, attachment and a side-path variant added 2026-12-14 (task 706).

Every figure in a table is **published** (a source `[Cn]`, listed at the end with the date it
was read), **derived** (computed from published figures, the computation given) or **ours** (an
estimate, with its basis). Lengths in millimetres; loads are test loads (1.5 x design) unless
stated. Nothing here is a lab's finding or a listing.

## Findings

1. **One envelope does not cover a majority of every view.** A 1/4-in-class blind fastener
   through the bottom-flange tracker slots (E2: body 6.4, grip 2.2-6.2, blind side 16 dia x 16)
   fits the c-Si frames (79 % of 2024 US utility-scale capacity [C4]) on the three trackers that
   hold ~90 % of the 2025 US market [C1]: **71.1 % of module x tracker pairings** at base shares.
   If First Solar's share is at its upper estimate (48.3 %, derived below), the same envelope
   covers **46.6 %**, less than a majority.
2. **First Solar's modules have no bottom-flange holes.** Series 7 (steel back rails, 0.894/1.09
   thick) and Series 6 Plus mount by clips or clamps hooked sideways through slots in the rail or
   frame wall [C15] [C16]. A vertical through-flange fastener cannot serve them; they need a
   horizontal (side-slot) variant or a clip.
3. **The c-Si frame side is one size.** The 2382 x 1134 standard of nine makers fixes the 400 /
   790 / 1400 hole spans [C7]; Canadian Solar, Jinko, Trina and Qcells all put 7-wide x 10-long
   slots at 400 and 790 [C8] [C11] [C12] [C14]. The 7 mm slot width caps the body at about
   6.8 (1/4 in); an M8-class body (E3) fits none of them (0 %).
4. **The blind side has room.** About 21 mm (30 mm frames) to 26 mm (35 mm frames) between the
   flange and the laminate, and about 9 mm radially from the hole centre to the frame's upright
   (both ours, from drawings). A 16 mm bearing (the washer OD the makers ask for [C8] [C13])
   spans a 10 mm slot with 3 mm land a side, but no bearing that fits (<= 18) spans the 14 mm
   M8 slots with 2.5 mm land.
5. **Grip is the variant driver, and it is mostly unpublished.** Only Jinko's flange (1.7 [C11])
   and PV Hardware's rails (1.0 and 1.5 [C10]) are published; no top-three tracker publishes its
   rail or clamp gauge. With ours ranges the stack is 3.0-5.0; one grip range of 2.2-6.2 covers it.
6. **Today's joints are all two-sided; bonding rides on the fastener or an added part.**
   Nextpower: 1/4-in pin from above, collar swaged below, the pin and collar being the grounding
   means [C17] [C18]; GameChange: star bolt and nut, the star teeth bonding [C23]; Array: a clamp
   with integrated grounding or a strip [C17] [C20]; Arctech: M6 bolt, nut and washers [C17]. Only
   Nextpower's pending clip patent sets a blind rivet from one side, and it bonds with the clip's
   tabs, an extra part [C25].
7. **First Solar's installed US share is 14-21 %, not 21-48 % (task 706).** LBNL counts thin
   film at 21 % of 2024 [C4] and 14 % of 2025 [C32] US utility-scale capacity built; First
   Solar is the only thin-film maker at that scale (ours). The 48.3 % (2025) and 31.7 % (2024)
   from module sales are ceilings: First Solar books a sale at shipment, and it sold ~30 GW
   into the US over 2024-2025 while ~13 GWdc of thin film was built (derived). Central used:
   **17.6 %**, the capacity-weighted installed share of 2024-2025. The risk is forward: the
   modules sold but not yet built could lift the share of 2026-2027 builds.
8. **A blind fastener can hold Series 7, conditionally; not Series 6 Plus.** Series 7 is held
   only by a clip pushed horizontally through a tracker bracket's wall, both back-rail webs and
   the far bracket wall, set from one side and never compressing the rail [C15] [C35]. A
   non-clamping blind fastener on that path (grip 44-49 across the bracket, ours) fits **if its
   body passes the web slot**, whose size is not published: the guide draws the clip ~3.5 thick
   (ours, scaled), so a round 1/4-in body (E4) likely does not pass and a flat strip (E5, 3 x 9)
   does. Series 6 Plus's SpeedSlot (7 x 30 [C16]) admits a 1/4-in body, but inside the frame
   only 3.5 mm stand above the slot centre (derived [C16]): no blind side bears there, and no
   tracker puts a wall beside the slot.
9. **The incumbent for Series 7 already is one-sided and torque-free.** ARaymond's PowAR Wedge
   FS7 (hardened steel clip, installed and removed from below with a power-tool bit, "screwless
   design eliminates periodic torque control") is the clip First Solar's brochure shows on
   Array's clamp [C35] [C36]; Nextracker patents a sliding spring clip in a slotted saddle
   [C37]. A second variant competes with these, not with a bolt.

## Market shares used

| Figure | Value | Source or basis |
|---|---|---|
| c-Si share of US utility-scale capacity added in 2024 | 79 % (thin film 21 %) | LBNL Utility-Scale Solar 2025 [C4] |
| Single-axis tracking in new US utility projects, 2024 | 99 % | LBNL [C4] |
| First Solar modules sold in 2025 | 17.5 GW | 10-K FY2025 [C5] |
| First Solar net sales 2025: US / all | 4,994.7 / 5,219.4 MUSD | 10-K FY2025 [C5] |
| US utility-scale installs 2025 | 34.7 GW | SEIA / Wood Mackenzie via pv magazine USA [C6] |
| First Solar share, upper estimate | 48.3 % | derived: 17.5 x 4,994.7 / 5,219.4 / 34.7; assumes all US sales are utility-scale and installed the year sold |
| Thin film, share of US utility-scale capacity built in 2025 | 14 % (c-Si 86 %); 2025: 28.6 GWac / 36.2 GWdc built, 0.8 GWac of unknown module type | LBNL Utility-Scale Solar 2026 Edition, slides 6, 19, 26 (PDF pages) [C32] |
| US utility-scale capacity built in 2024 | ~30 GWac | LBNL 2026 Edition [C32] |
| First Solar 2024: modules sold; US share of net sales | 14.1 GW; 93 % | First Solar 2024 Annual Report / 10-K FY2024 [C33] |
| US utility-scale installs 2024 | 41.4 GWdc | SEIA / Wood Mackenzie SMI 2024 Year in Review [C34] |
| First Solar 2025 production | 16.1 GW made, 17.5 GW sold; Malaysia + Vietnam (Series 6) 3.3 GW, India (Series 7) 2.8 GW; ~13 GW US nameplate | First Solar 2025 Annual Report [C39] |
| First Solar central share used | 17.6 % | derived: (21 x 30 + 14 x 27.8) / (30 + 27.8), installed 2024-2025 |
| Module share by c-Si maker (US utility) | not public | Wood Mackenzie's US leaderboard is paywalled; ours: c-Si 79 % split evenly over four makers' rows |
| First Solar split Series 7 / Series 6 Plus | half each (10.5 / 10.5 % at base) | ours: no public split. It sets E5's coverage; First Solar cut international Series 6 output to 3.3 GW in 2025 [C39], so Series 7's part is likely above half |
| Nextpower, US tracker share 2025 | above 50 % | Wood Mackenzie press release [C1]; pv magazine [C2] |
| Top three (Nextpower, Array, GameChange), US 2025 | nearly 90 % | [C1] [C2] |
| Array / GameChange, US 2025 | 21 / 19 % | ours: 90 - 50 = 40, Array ranked second [C1] |
| GameChange, US 2024 | 26 % (13.7 GWdc) | GameChange release citing Wood Mackenzie [C3] |
| Global 2025 ranks after Nextpower | GameChange, Arctech, Array, PV Hardware | [C1] |

## Module frames (R1)

| Maker, model | Share used | Size; frame | Flange t / w | Tracker holes; spans | Approved tracker mounting; test loads | Source or basis |
|---|---|---|---|---|---|---|
| Canadian Solar CS6.2-66TB | 19.75 % (ours) | 2382 x 1134 x 30; anodized Al alloy | not dimensioned (ours 1.5-2.0) / 30 | 8 slots 10 x 7 at 400, 790 (M6); 4 slots 14 x 9 at 1400 (M8) | 1P bolting with 16 mm washer: 400 +1800/-1800; 790, 1400 +2800/-2400. 1P clamping (>= 400, 40 long): +1400/-1400 | [C8] [C9] |
| JinkoSolar JKM-66HL4M-BDV | 19.75 % (ours) | 2382 x 1134 x 30; anodized Al alloy | 1.7 / 28 | 10 x 7 at 400, 790; 14 x 9 at 1400; rows 1096 apart | NX standard rail (400): +1800/-1800; ATI V3 400 mm thru-bolt rail: +1800/-1800 | [C10] [C11] |
| Trina TSM-NEG19RC.20 | 19.75 % (ours) | 2382 x 1134 x 30; anodized Al alloy | not dimensioned (ours 1.5-2.0) / 28.5 | 8 slots 7 x 10 (M6, 8-12 N m); 4 slots 9 x 14 (M8, 16-20 N m) | bolted, 1400, rails along long side: +3600/-2400; stainless washers >= 1.5 thick, 16-18 OD; no tracker table | [C12] [C13] |
| Qcells Q.PEAK DUO XL-G10.X | 19.75 % (ours) | 2216 x 1045 x 35; anodized Al alloy | not published (ours 1.5-2.0) | 7 x 10 at 400, 790 (M6, washer >= 13.2 OD); 8.5 x 16 at 1308 (M8) | 400: +2400/-2400; 790: +3000/-3000 | [C14] |
| First Solar Series 7 TR1 (steel) | 10.5 % (ours) | 2300 x 1216 x 56; steel back rails, G115 galvanized | back rail 0.894 / 1.09 thick | 4 or 6 slots through both webs of each back rail at 200 and 500 c/c, rails 650 c/c, 283 from the long edge; slot size not published (ours 4 x 12); rail ~41-43 wide outside (ours, scaled) | clips through the slots onto a hat bracket; no compression of the rail: 200 c/c +2400/-2400; 500 c/c +3200/-3200 | [C15] |
| First Solar Series 6 Plus | 10.5 % (ours) | 2024 x 1245 x 35; aluminium | not published | SpeedSlot 7 x 30 through the 3 mm frame wall, centre 9.4 above the frame bottom, 8 a side at 200 / 400 / 600 from centre; box section above from 12.9 | top or SpeedSlot clamps 400-1200 c/c: +2400/-2400; clamp force <= 5500 N; Array RapidClamp on DuraTrack | [C16] [C21] |
| Nextpower NX CoreFrame (steel) | 0 (new; no share) | 30 and 35 high; roll-formed high-strength steel, Zn-Al-Mg | not published | not published | on NX Horizon at 400: 35 mm deflection at 2000 Pa against 100 for aluminium | [C26] |
| Frame alloy, temper (all aluminium rows) | - | 6063 or 6082, T5/T6, in a frame extruder's sheet; module makers state only "anodized aluminium alloy" | - | - | anodising thickness: not published by any maker read | [C31] [C9] [C11] [C12] |
| Room above the flange to the laminate | - | 21.3 (30 frames), 26.3 (35 frames) | - | - | ours: frame height - 1.7 flange - 5.0 laminate (2.0 + 2.0 glass [C9] + 1.0) - 2.0 top lip | ours |
| Radial room from hole centre to the upright | - | 9 | - | - | ours: hole 19 from the edge [C11] - 10 upright read from drawings [C9] | ours |

## Tracker module rails (R2)

| Tracker | US share | What the module sits on | Rail t; hole | Fastener | Bonding; listing | Set from one side? | Source or basis |
|---|---|---|---|---|---|---|---|
| Nextpower NX Horizon | > 50 % [C1] | module rail per module side (short rail V2.4.9 / V2.4.10, parts 21190 / 21191), tab in the round tube's hole; galvanized steel | gauge not published (ours 1.5-2.5); hole ours 7.1 inside Huck 1/4-in BobTail 6.4-7.1 [C30] | 1/4-in pin + swaged collar (Huck BobTail, head OD 16.8); 4 a module at 400, 8 with a 1180 supplemental rail at 400 + 1155 | pin and collar accepted as the grounding means (mechanism not stated); system listed UL 2703 | no: pin from above, collar swaged below | [C17] [C18] [C19] |
| Array DuraTrack HZ v3 / OmniTrack | 21 % (ours) | no rail: clamps on the octagonal tube; c-Si by 400 mm thru-bolt clamp (21011 / 21063) or 300 / 400 mm frame clamps; pre-galv, HDG steel and aluminium | not published (ours 2.0-3.0; hole ours 9) | one bolt per clamp (size not published) | clamps with integrated grounding; Array grounding strip; UL 3703 with UL 2703 bonding tests | unknown | [C10] [C17] [C20] [C21] [C22] |
| GameChange Genius Tracker | 19 % (ours; 26 % in 2024 [C3]) | SpeedClamp 470 mm frame clamp (no holes) or bolted purlins (FlexRail) with widened slots; posts G235 (55 um) | not published (ours 1.5-2.5; slot ours 9) | oversized flange star bolt with integrated star washer + serrated flange nyloc nut | star-washer teeth; structure in the grounding path per UL 2703; UL 2703 / UL 3703 | no: bolt and nut | [C23] [C24] |
| Arctech SkyLine II (global 3rd) | not published | 440 mm rail a side at 400 holes (1P); 730 mm rail with 80 mm clamp | not published | M6 bolt + spring washer + plain washer OD 16-18 | not published; listing not found | no | [C1] [C17] |
| PV Hardware AXONE Duo Infinity (global 5th) | not published | short rail 91 x 428 x 1 at 400 holes; long rail 29 x 1228 x 1.5 at 400 and 1200 | 1.0 / 1.5 | not published | not published | unknown | [C1] [C10] |

## Compatibility map and coverage (R3)

Rules in `coverage.py` (all ours): the envelope's axis must match the frame's hole axis
(vertical through the bottom flange); body + 0.2 must pass the frame slot's width and the rail
hole; the blind side must bear 2.5 beyond each end of the slot, fit within the radial room
(diameter / 2 <= 9) and the room above the flange; the grip range must contain flange + rail
at both ends of their ranges; the tracker must offer a holed option. "By module" counts a
module when it fits at least one tracker with share > 0; "by tracker" likewise; "module x
tracker" weights each pairing by both shares, taken as independent (ours). Unknown figures
count as not fitting. Envelopes (ours): E1 and E2 take NX's 1/4-in body [C18] and the 16 mm
washer OD the makers ask for [C8] [C13]; E3 an M8 body for the 14 x 9 slots.

The script's output, verbatim:

Pairing map (module x tracker with a published or estimated share > 0):
| Module | Tracker | Grip: flange + rail (mm) | Frame hole (mm) | Rail hole (mm) | Blind-side room (mm) | Basis |
|---|---|---|---|---|---|---|
| M1 Canadian Solar | T1 Nextpower (Nextracker) | 3.0-4.5 | 10 x 7 | 7.1 | 21.3 | derived from the CSVs (ours where they say so) |
| M1 Canadian Solar | T2 Array Technologies | 3.5-5.0 | 10 x 7 | 9.0 | 21.3 | derived from the CSVs (ours where they say so) |
| M1 Canadian Solar | T3 GameChange Solar | 3.0-4.5 | 10 x 7 | 9.0 | 21.3 | derived from the CSVs (ours where they say so) |
| M2 JinkoSolar | T1 Nextpower (Nextracker) | 3.2-4.2 | 10 x 7 | 7.1 | 21.3 | derived from the CSVs (ours where they say so) |
| M2 JinkoSolar | T2 Array Technologies | 3.7-4.7 | 10 x 7 | 9.0 | 21.3 | derived from the CSVs (ours where they say so) |
| M2 JinkoSolar | T3 GameChange Solar | 3.2-4.2 | 10 x 7 | 9.0 | 21.3 | derived from the CSVs (ours where they say so) |
| M3 Trina Solar | T1 Nextpower (Nextracker) | 3.0-4.5 | 10 x 7 | 7.1 | 21.3 | derived from the CSVs (ours where they say so) |
| M3 Trina Solar | T2 Array Technologies | 3.5-5.0 | 10 x 7 | 9.0 | 21.3 | derived from the CSVs (ours where they say so) |
| M3 Trina Solar | T3 GameChange Solar | 3.0-4.5 | 10 x 7 | 9.0 | 21.3 | derived from the CSVs (ours where they say so) |
| M4 Qcells | T1 Nextpower (Nextracker) | 3.0-4.5 | 10 x 7 | 7.1 | 26.3 | derived from the CSVs (ours where they say so) |
| M4 Qcells | T2 Array Technologies | 3.5-5.0 | 10 x 7 | 9.0 | 26.3 | derived from the CSVs (ours where they say so) |
| M4 Qcells | T3 GameChange Solar | 3.0-4.5 | 10 x 7 | 9.0 | 26.3 | derived from the CSVs (ours where they say so) |
| M5 First Solar | T1 Nextpower (Nextracker) | 44.0-49.0 (side path, both bracket walls) | 12 x 4 (side slot) | bracket slot = frame slot | 200 | derived from the CSVs (ours where they say so) |
| M5 First Solar | T2 Array Technologies | 44.0-49.0 (side path, both bracket walls) | 12 x 4 (side slot) | bracket slot = frame slot | 200 | derived from the CSVs (ours where they say so) |
| M5 First Solar | T3 GameChange Solar | 44.0-49.0 (side path, both bracket walls) | 12 x 4 (side slot) | bracket slot = frame slot | 200 | derived from the CSVs (ours where they say so) |
| M6 First Solar | T1 Nextpower (Nextracker) | 3.0 wall; no tracker wall beside the slot | 30 x 7 (side slot) | tongue clamp under the frame | 25 | derived from the CSVs (ours where they say so) |
| M6 First Solar | T2 Array Technologies | 3.0 wall; no tracker wall beside the slot | 30 x 7 (side slot) | tongue clamp under the frame | 25 | derived from the CSVs (ours where they say so) |
| M6 First Solar | T3 GameChange Solar | 3.0 wall; no tracker wall beside the slot | 30 x 7 (side slot) | tongue clamp under the frame | 25 | derived from the CSVs (ours where they say so) |

First Solar's share, three ways:
| First Solar share of US utility-scale | 2024 % | 2025 % | Basis |
|---|---|---|---|
| Installed (thin film, LBNL) | 21.0 | 14.0 | published [C4] [C32]; thin film taken as First Solar (ours) |
| Modules sold to the US / utility installs | 31.7 | 48.3 | derived: [C33] [C34] [C5] [C6]; a ceiling, sales lead installs |
| Central used: installed 2024-2025, capacity-weighted | 17.6 | 17.6 | derived: coverage.py from [C4] [C32] |

Coverage, base shares (modules: LBNL 2024, c-Si 79 % / thin film 21 %; trackers: 2025):
| Envelope | Body / grip / blind side (mm) | By module % | By tracker % | Module x tracker % | Basis |
|---|---|---|---|---|---|
| E1 1/4-in class narrow grip | d 6.4; grip 2.6-4.6; blind d 16 x h 12; vertical | 79.0 | 69.0 | 54.5 | derived: coverage.py |
| E2 1/4-in class wide grip | d 6.4; grip 2.2-6.2; blind d 16 x h 16; vertical | 79.0 | 90.0 | 71.1 | derived: coverage.py |
| E3 M8 class | d 8; grip 2.6-5.2; blind d 20 x h 16; vertical | 0.0 | 0.0 | 0.0 | derived: coverage.py |
| E4 1/4-in class horizontal through rail slots | d 6.4; grip 42-50; blind d 16 x h 10; horizontal | 0.0 | 0.0 | 0.0 | derived: coverage.py |
| E5 strip blind clip horizontal | strip 3 x 9; grip 42-50; blind d 18 x h 10; horizontal | 10.5 | 90.0 | 9.4 | derived: coverage.py |
| E2 + E5 two variants | either envelope | 89.5 | 90.0 | 80.5 | derived: coverage.py |

Coverage, First Solar at the central 17.6 % (installed 2024-2025, derived):
| Envelope | Body / grip / blind side (mm) | By module % | By tracker % | Module x tracker % | Basis |
|---|---|---|---|---|---|
| E1 1/4-in class narrow grip | d 6.4; grip 2.6-4.6; blind d 16 x h 12; vertical | 82.4 | 69.0 | 56.8 | derived: coverage.py |
| E2 1/4-in class wide grip | d 6.4; grip 2.2-6.2; blind d 16 x h 16; vertical | 82.4 | 90.0 | 74.1 | derived: coverage.py |
| E3 M8 class | d 8; grip 2.6-5.2; blind d 20 x h 16; vertical | 0.0 | 0.0 | 0.0 | derived: coverage.py |
| E4 1/4-in class horizontal through rail slots | d 6.4; grip 42-50; blind d 16 x h 10; horizontal | 0.0 | 0.0 | 0.0 | derived: coverage.py |
| E5 strip blind clip horizontal | strip 3 x 9; grip 42-50; blind d 18 x h 10; horizontal | 8.8 | 90.0 | 7.9 | derived: coverage.py |
| E2 + E5 two variants | either envelope | 91.2 | 90.0 | 82.1 | derived: coverage.py |

Coverage, First Solar at its upper estimate of 48.3 % (derived):
| Envelope | Body / grip / blind side (mm) | By module % | By tracker % | Module x tracker % | Basis |
|---|---|---|---|---|---|
| E1 1/4-in class narrow grip | d 6.4; grip 2.6-4.6; blind d 16 x h 12; vertical | 51.7 | 69.0 | 35.7 | derived: coverage.py |
| E2 1/4-in class wide grip | d 6.4; grip 2.2-6.2; blind d 16 x h 16; vertical | 51.7 | 90.0 | 46.6 | derived: coverage.py |
| E3 M8 class | d 8; grip 2.6-5.2; blind d 20 x h 16; vertical | 0.0 | 0.0 | 0.0 | derived: coverage.py |
| E4 1/4-in class horizontal through rail slots | d 6.4; grip 42-50; blind d 16 x h 10; horizontal | 0.0 | 0.0 | 0.0 | derived: coverage.py |
| E5 strip blind clip horizontal | strip 3 x 9; grip 42-50; blind d 18 x h 10; horizontal | 24.1 | 90.0 | 21.7 | derived: coverage.py |
| E2 + E5 two variants | either envelope | 75.9 | 90.0 | 68.3 | derived: coverage.py |

Reading: E2 adds Array by its wider grip (ours 3.5-5.0 stack). The by-module figure is set by
First Solar alone: every c-Si row fits E1 and E2, no First Solar row fits any vertical envelope.
E4 and E5 run along First Solar's side path (task 706, below): E4's round 1/4-in body does not
pass the Series 7 web slot (4 high, ours), E5's 3 x 9 strip does; neither reaches Series 6 Plus.

**Majority (task 706).** One variant (E2) holds a majority of US module x tracker pairings at
every installed First Solar share published: **71.1 %** at 21 % (2024) and **74.1 %** at the
central 17.6 %; it falls to **46.6 %** only at the 48.3 % ceiling from 2025 sales, which LBNL's
installed 14 % for 2025 contradicts. Two variants (E2 + the E5 strip blind clip for Series 7)
hold a majority at every share: **80.5 / 82.1 / 68.3 %** (base / central / upper). Tightest
margins: E2 alone at the ceiling is 3.4 points short of 50 %; E2 + E5 at the ceiling is 18.3
points above, but rests on Series 7 being half of First Solar (ours; at the ceiling E2 + E5
keeps a majority while Series 7 is at least 8 % of First Solar); E5's strip clears the
Series 7 slot by 0.8 mm in height against a slot size that is not published (ours 4 x 12), and
its blind tip spans the slot by 0.5 mm a side beyond the 2.5 mm land; the 1/4-in body clears
the c-Si 7 mm slot by 0.4 mm.

## First Solar attachment on the top three trackers (task 706)

Series 7 TR1 (steel back rails, G115, webs 0.894 / 1.09 [C15]) mounts only by clips through the
back-rail slots onto a bracket, with no compression of the rail and no hardware on its horizontal
faces [C15]. Series 6 Plus (aluminium frame) mounts by top clamps or by SpeedSlot clamps whose
3 mm-notched tongue enters the slot, at most 5,500 N clamp force [C16].

| Tracker | Series 7: part; holes; stack; reach | Series 6 Plus: part; holes; stack; reach | Source or basis |
|---|---|---|---|
| Nextpower NX Horizon | U-saddle on the tube receiving the back rail, slots through both saddle walls 200 apart, galvanized spring clip sliding in the saddle to hook the rail (patent; product and gauge not published); clip axis horizontal, set from one side | shared rail self-locating under two adjacent frames; clamps pass through the frame slots and are tightened to the rail (Series 6, 2018); gauge not published; reached from below | [C37] [C38]; ours that the patent is the Series 7 part |
| Array DuraTrack HZ v3 | Array clamp on the octagonal tube with walls beside the back rail; ARaymond clip through clamp and rail slots; gauge not published (ours 1.5-3.0) | RapidClamp: one bolt per module through the SpeedSlot onto the octagonal tube (2020); bolt size not published | [C36] [C21] |
| GameChange Genius Tracker | Series 7 listed as supported; part not published (ours: a slotted bracket, the only mount the guide allows) | Series 6 listed as supported; part not published | [C23] [C15] |
| Every tracker (First Solar's rule) | clip passes bracket wall, web, web, bracket wall; clip rests on the slot's flat; stack across ~44-49 (ours) | tongue >= 12 wide, 10 beyond the frame's inner edge or retained; >= 35 mm bearing under the flange | [C15] [C16] |

Can a blind fastener hold First Solar through the existing slots? (R3, ours unless cited)

| Path | Answer | Geometry | Basis |
|---|---|---|---|
| Series 7, across the bracket and both webs, non-clamping | **conditional yes** | axis horizontal, parallel to the tube; grip 44-49 (bracket outside width); blind side beyond the far bracket wall, ~200 along the axis and ~20 radial free; body must pass the web slot (not published; ours 4 x 12): a 3 x 9 strip (E5) passes, a 6.4 round body (E4) only if the slot is >= 6.6 high | [C15] [C35]; ours |
| Series 7, one web clamped to one bracket wall | no, without First Solar's evaluation | it compresses the web against the bracket, which the guide forbids; the far side would need a second fastener | [C15] |
| Series 6 Plus, through the SpeedSlot | no | the 6.4 body passes the 7 x 30 slot with 0.4 to spare, but only 3.5 above the slot centre inside the frame (box section at 12.9) and no tracker wall beside the slot to clamp | [C16]; derived |
| Series 6 Plus, replacing the clamp's bolt from below | conditional, not counted | vertical through the rail and the tongue plate; the blind side sits in the gap between frames (>= 6 [C16]), so it needs a gap above ~18 that no tracker publishes | ours |
| Strength, Series 7 at 3,200 Pa test load, 500 c/c | not binding | 2.80 m2 x 3,200 / 4 = 2,240 N a clip, 1,120 N a web; bearing of a 6.4 body in 0.894 steel ~5 kN (2.5 d t fu, fu ours 360 MPa) | derived; ours |

## Competitors for a First Solar variant (R5, task 706)

| Product | What it is | Source |
|---|---|---|
| ARaymond PowAR Wedge FS7, article 269609 | screwless hardened-steel clip with Zn-Fe diffusion coating; one step, from below, with a power-tool bit; no periodic torque control; bonding "subject to conditions" | [C35] (leaflet 2026-03-30) |
| Array clamp + ARaymond clip | shown on DuraTrack HZ v3 in First Solar's Series 7 brochure | [C36] |
| Nextracker saddle and sliding clip | spring clip moves from open to closed in a slotted saddle; no bolt | [C37] |
| Array RapidClamp (Series 6) | one bolt per module through SpeedSlot | [C21] |

## Bonding (R5)

| Item | Finding | Source or basis |
|---|---|---|
| UL 2703 bonding tests | bonding path resistance (clause 13), temperature cycling (17), humidity (18), bonding conductor (22) | ETL report for a racking system [C27] |
| UL 2703 conditioning before resistance is measured | bonding conductor 135 % and 200 %, limited short circuit, 200 thermal cycles, 10 humidity cycles | racking maker's summary [C28] |
| Fault current | the limited short-circuit test puts 5,000 A through the bond | Solar Builder on a UL 2703 test [C29] |
| Pass values (milliohm limit) | not public; the standard is paywalled | ours: not bought (out of scope) |
| How makers bond through anodising | a device must pierce the anodic film (Jinko); Nextpower pin and collar (mechanism not stated); GameChange star-washer teeth; Array clamp with integrated grounding or a strip; Nextpower's patent: clip tabs that pierce the anodising when the rivet sets | [C10] [C17] [C23] [C20] [C25] |
| First Solar | bonding clamps allowed when listed; else lugs with paint-cutting star washer in marked holes | [C15] |

## Gaps visible from here (R6)

| Gap | Why it matters | Source or basis |
|---|---|---|
| First Solar (14-21 % installed; ceiling 48 % from sales) has no bottom-flange hole | one variant holds a majority at installed shares; a second, horizontal strip variant for Series 7 holds it at the ceiling too | [C15] [C16] [C32]; derived share |
| Grip spans ~3.0-5.0 across the top three trackers | one long-grip blind fastener (E2) or two grips | ours, from the map |
| Only Jinko's flange and PV Hardware's rails are published | the grip range rests on ours ranges until a maker drawing or a measurement replaces them | [C10] [C11] |
| Bonding is by a named extra part or tooth today (star washer, strip, clip tabs) | a fastener that bonds by itself removes a part; no catalogue blind rivet does | [C17] [C23] [C25] |
| No top-three joint is set from one side | every joint needs access above and below the rail, or a clip | [C17] [C18] [C23] |
| Clamp-only options (GameChange SpeedClamp, Array frame clamps) use no holes | a through-hole fastener needs the tracker's holed option there | [C17] [C24] |

## Not found, or not public

US utility module shares by c-Si maker; any top-three tracker's rail or clamp gauge and hole
size; the alloy, temper and anodising thickness of any maker's frame; the flange thickness
of Canadian Solar, Trina and Qcells; the Series 7 back-rail slot size and rail width; every
tracker's Series 7 bracket gauge and GameChange's Series 7 part; First Solar's Series 7 /
Series 6 Plus split of US sales; UL 2703 pass values;
NX CoreFrame dimensions; Arctech's and PV Hardware's fasteners and listings.

## Sources

- [C1] Wood Mackenzie, "The global solar tracker market reached 134 GWdc and grew 19% in 2025" (press release, June 2026). <https://www.woodmac.com/press-releases/global-solar-tracker-market-share-2025/>, read 2026-12-14.
- [C2] pv magazine, "Global solar tracker market grew 19% in 2025", 2026-06-09. <https://www.pv-magazine.com/2026/06/09/global-solar-tracker-market-grew-19-in-2025/>, read 2026-12-14.
- [C3] GameChange Solar release (Cision via AAP), 2025-08-12, citing Wood Mackenzie 2025 report. <https://aapnews.aap.com.au/news/cision20250812AE49764>, read 2026-12-14.
- [C4] LBNL, Utility-Scale Solar 2025 Data Update, slides (Oct 2025), slides 25-26. <https://emp.lbl.gov/sites/default/files/2025-10/Utility%20Scale%20Solar%202025%20Edition%20Slides.pdf>, read 2026-12-14.
- [C5] First Solar, Form 10-K FY2025. <https://www.sec.gov/Archives/edgar/data/1274494/000127449426000021/fslr-20251231.htm>, read 2026-12-14.
- [C6] pv magazine USA, "U.S. solar industry adds 43 GW in 2025", 2026-03-11 (SEIA / Wood Mackenzie SMI 2025 YIR). <https://pv-magazine-usa.com/2026/03/11/u-s-solar-industry-adds-43-gw-in-2025-leading-capacity-additions-for-fifth-consecutive-year/>, read 2026-12-14.
- [C7] Trina Solar, nine makers' standard 2382 x 1134 and 400 / 790 / 1400 holes, 2023-07-07. <https://www.trinasolar.com/en-glb/20230707-0526/>, read 2026-12-14.
- [C8] CSI Solar (Canadian Solar), Installation manual of PV modules v3.3, July 2026, section 6.4. <https://static.csisolar.com/wp-content/uploads/sites/2/2026/07/31124738/CS_Installation-Manual_PV-Modules_EN-v3.3-EN.pdf>, read 2026-12-14.
- [C9] Canadian Solar, TOPBiHiKu6 CS6.2-66TB datasheet v1.91 (drawing, page 2). <https://static.csisolar.com/wp-content/uploads/2022/09/30161023/CS-Datasheet-TOPBiHiKu6_TOPCon-Gen2_CS6.2-66TB_v1.91_EN_F76S.pdf>, read 2026-12-14.
- [C10] JinkoSolar, Global Installation Manual A1.8 (2026-05), Table 8 and 5.4. <https://www.jinkosolar.com/uploads/%5BFINAL%5D%20JinkoSolar%20Global%20Installation%20Manual_202605_A1.8-EN.pdf>, read 2026-12-14.
- [C11] JinkoSolar US, Eagle G7B JKM615-640N-66HL4M-BDV datasheet (drawing, page 2; flange as transcribed in `solar-bay-assembly` bay/sources.md at 0fb1a82). <https://jinkosolar.us/wp-content/uploads/2025/09/30mm-EAGLE-G7B-JKM615-640N-66HL4M-BDV-F1-US.pdf>, read 2026-12-14.
- [C12] Trina Solar, TSM-NEG19RC.20 datasheet (2025_D). <https://www-cdn.trinasolar.com/wwwstorage/sites/5/DT-M-0045-AUS-EN-K-Datasheet_Vertex_NEG19RC.20_625-650-2025_D-web.pdf>, read 2026-12-14.
- [C13] Trina Solar, Vertex Series user manual UM-M-0002, 6.2.1. <https://www-cdn.trinasolar.com/wwwstorage/sites/5/UM-M-0002-PP7-Trina-Solar-Vertex-Series-User-Manual_EN.pdf>, read 2026-12-14.
- [C14] Qcells, Q.PEAK DUO XL-G10.X BFG/BGT installation manual (North America, rev 01), copy on ressupply.com. <https://ressupply.com/documents/qcells/Q.PEAK_DUO_XL-G10.X_BFG_BGT_Installation.pdf>, read 2026-12-14.
- [C15] First Solar, Series 7 TR1 user guide MPD-00752-07-US Rev 1.7, sections 6-7. <https://firstsolar.com/-/media/First-Solar/Technical-Documents/User-Guides/Series-7-TR1-User-Guide.ashx?la=en>, read 2026-12-14.
- [C16] First Solar, Series 6 Plus user guide MPD-00895-06-G Rev 2.5, section 7. <https://firstsolar.com/-/media/First-Solar/Technical-Documents/User-Guides/Series-6-Plus-User-Guide.ashx?la=en>, read 2026-12-14.
- [C17] Canadian Solar, Bifacial module installation manual 1.6 (May 2020): approved trackers and Annex B grounding. <https://ressupply.com/documents/canadian_solar/Bifacial_Module_Installation_Manual.pdf>, read 2026-12-14.
- [C18] Nextracker, NX Horizon 2.4.1 with Short Rails installation manual PDM-000176 Rev E (2022), Scribd copy via Wayback. <http://web.archive.org/web/20260128133132/https://www.scribd.com/document/933935626/PDM-000176-Horizon-2-Self-Powered-Short-Rail-IM-Rev-E>, read 2026-12-14.
- [C19] Nextracker, NX Horizon datasheet MKT-000060-C, in Kane County IL zoning petition 4690. <https://www.kanecountyil.gov/FDER/Zoning%20Petitions%20Documents/4690_06_Equipment_Specifications.pdf>, read 2026-12-14.
- [C20] Array Technologies, DuraTrack datasheet, September 2022 (Kane County IL filing). <https://kanecountyil.gov/FDER/Zoning%20Petitions%20Documents/Array%20Datasheet_DuraTrack_September%202022.pdf>, read 2026-12-14.
- [C21] Solar Power World, "Array Technologies releases single-bolt clamp...", 2020-02. <https://www.solarpowerworldonline.com/2020/02/array-technologies-releases-single-bolt-clamp-for-11-second-module-installations/>, read 2026-12-14.
- [C22] pv magazine press release, "DuraTrack HZ v3 Solar Tracker Receives Formal UL 2703 3703 Approval". <https://www.pv-magazine.com/press-releases/duratrack-hz-v3-solar-tracker-receives-formal-ul-2703-3703-approval_100021041>, read 2026-12-14.
- [C23] GameChange Solar, Genius Tracker 1P-2R technical datasheet 1-11-2023 (Wayback copy). <https://web.archive.org/web/2025id_/https://gamechangesolar.com/downloads/tracker/GameChange-Solar-Genius_Tracker-1P-2R-Technical_Datasheet-1-11-2023.pdf>, read 2026-12-14.
- [C24] GameChange Solar, White paper: Module flexibility for single axis trackers. <https://www.gamechangesolar.com/_files/ugd/9011e5_2c9cbf1a083b4df2a3cd53a75d29132d.pdf>, read 2026-12-14.
- [C25] Nextpower, US 2026/0085708 A1, "Blind rivet retaining clip for solar module" (pending; published 2026-03-26). <https://patents.google.com/patent/US20260085708A1/en>, read 2026-12-14.
- [C26] TaiyangNews, "Nextpower develops steel frame to address PV module reliability". <https://taiyangnews.info/technology/nextpower-develops-steel-frame-to-address-pv-module-reliability>, read 2026-12-14.
- [C27] Intertek, Constructional Data Report 101992783LAX-001 (UL 2703 Ed. 1) for Pegasus Solar, test summary. <https://www.pegasussolar.com/wp-content/uploads/2018/11/ETL-UL-STD-2703-Edition-1-Report-for-Pegasus-Solar.pdf>, read 2026-12-14.
- [C28] PanelClaw, clawFR 10 degree installation manual 9910045 Rev A (2019), Appendix A (LA County filing). <https://dpw.lacounty.gov/bsd/lib/fp/Small%20Residential%20Rooftop%20Solar%20Energy%20Systems/LA%20County%20Recognized%20UL%202703%20Racking%20Systems/Panelclaw%20clawFR%2010%20Degree%20Installation%20Guide.pdf>, read 2026-12-14.
- [C29] Solar Builder, "Ecolibrium Solar walks us through the UL 2703 testing process" (Wayback copy). <https://web.archive.org/web/2024id_/https://solarbuildermag.com/news/ecolibrium-solar-ul-2703-testing-process/>, read 2026-12-14.
- [C30] Huck fastening systems catalogue (Boellhoff), BobTail hole sizes; copied from `solar-bay-assembly` bay/sources.md [S32] at 0fb1a82. <https://web.archive.org/web/2025/https://media.boellhoff.com/files/pdf12/huck-en.pdf>, read 2026-11-24.
- [C31] Shanghai Metal, specification "Aluminum extrusion profile for solar panel" (frame extruder). <https://www.shanghaimetal.com/upfile/2020/03/23/20200323105234-技术规格书-SPECIFICATION-Aluminum-Extrusion-Profile-For-Solar-Panel.pdf>, read 2026-12-14.
- [C32] LBNL, U.S. Utility-Scale Solar, 2026 Edition, slides (October 2026), slides 6, 19, 26 (PDF pages). <https://eta-publications.lbl.gov/sites/default/files/2026-10/utility_scale_solar_2026_edition_slides.pdf>, read 2026-12-14.
- [C33] First Solar, 2024 Annual Report (with Form 10-K FY2024): 14.1 GW sold, US 93 % of net sales. <https://s202.q4cdn.com/499595574/files/doc_financials/2024/ar/First-Solar-2024-Annual-Report-Web-Ready.pdf>, read 2026-12-14.
- [C34] SEIA / Wood Mackenzie, Solar Market Insight Report 2024 Year in Review (March 2025): utility-scale 41.4 GWdc. <https://www.seia.org/research-resources/solar-market-insight-report-2024-year-in-review>, read 2026-12-14.
- [C35] ARaymond Energies, PowAR Wedge FS7 leaflet, 2026-03-30. <https://media.araymond.com/raygroup/image/upload/Collections/ARaymond-Energies_PowAR-Wedge_FS7_leaflet_EN.pdf>, read 2026-12-14.
- [C36] First Solar, Series 7 TR1 brochure (April 2024), page 3: "Clamp design by Array Technologies, Inc. Clip design by ARaymond." <https://firstsolar.com/-/media/First-Solar/Technical-Documents/Series-7/FirstSolar_Series7-TR1_BR.ashx?la=en>, read 2026-12-14.
- [C37] Nextracker LLC, US 12,476,579 B2, "Solar module rail couplings for solar tracker" (filed 2024-03-15, granted 2025-11-18). <https://patents.google.com/patent/US12476579B2/en>, read 2026-12-14.
- [C38] PV Tech, "NEXTracker provides error-proof rail alignment in First Solar Series 6 panel installs", 2018-08-24. <https://www.pv-tech.org/nextracker-provides-error-roof-rail-alignment-in-first-solar-series-6-panel>, read 2026-12-14.
- [C39] First Solar, 2025 Annual Report (with Form 10-K FY2025): production by plant, US 96 % of net sales. <https://s202.q4cdn.com/499595574/files/doc_financials/2025/ar/FSLR-2025-Annual-Report-web.pdf>, read 2026-12-14.
