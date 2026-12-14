# Prior art: blind, self-aligning, self-bonding module fasteners

What is already sold, announced, granted or pending for fastening a PV module frame to a tracker or
fixed-tilt rail from one side, aligning it as it is set, bonding it through anodising by itself, and with
no torque check. All sources were read on **2026-12-14**. This is an engineer's reading of products and
patent claims. It is **not** a legal opinion, a freedom-to-operate search or a validity view.

- `products.csv`: 23 products (R1), each with its source, the kind of source and how sure the row is.
- `patents.csv`: 54 documents (R2 and R5). 48 are solar documents and 6 are structural fasteners from
  outside solar. Each row gives the number, assignee, priority and publication dates, status as Google
  Patents records it (with a plain reading), the independent claim in one sentence and the features it
  covers. The source for every row is `https://patents.google.com/patent/<number>/en`.

Feature letters used below:

- **B**: blind, meaning set from one side.
- **A**: aligns or locates the module as it is set.
- **S**: bonds through anodising by itself, with no extra part.
- **T**: no torque check.
- **F**: fits several frames and rails.

## Findings

1. **No product or document found has all five features.** No combination that includes both **A** and
   **F** is covered. Every aligning design found locates with a feature made for one frame and rail
   pair: a pin, tab, slot or guide on a co-designed frame (Nextpower 2024-2025 applications, First Solar
   SpeedSlot, Array RapidClamp, Sarcos capture mounts). Every design that fits many frames tolerates
   misalignment rather than correcting it. ARaymond PowAR Cinch's datasheet says that "rail and frame
   holes don't need to be aligned".
2. **B + T is crowded.** It is covered by catalogue blind rivets (GESIPA SolarGrip, Huck Magna-Lok and
   Auto-Bulb), Nextracker's blind oversize rivets on NX Horizon (since 2015-16), ARaymond's PowAR clips
   (set from below, screwless), Array's screwless spring clip (US 12,088,241 B2) and SunPower's push-in
   clip (US 10,158,323 B2, now Nextpower's).
3. **B + T + S is claimed in marketing but not shown.** Nextracker calls its swaged module fasteners
   "self-grounding", with the mechanism unpublished. Its UL 3703 is a system listing. ARaymond claims
   grounding only "subject to conditions" that the customer must test. Howmet says the self-grounding
   BobTail lockbolt penetrates the finish, but a lockbolt is not set from one side. The only patent
   document that claims a blind rivet joint that bonds is **Nextpower US 2026/0085708 A1** (pending).
   It bonds through a **separate clip's tab**, not through the rivet.
4. **A + T + S as one product is FTC Solar's Cinch Clip on Pioneer (announced 2025-11).** The rail hook
   gives "immediate alignment" at placement, and the clip "secure[s] and bond[s]" with "no torque
   tools". No datasheet, listing or patent claim was found, and whether it is set from one side is not
   published.
5. **Robot-first fastening is now being claimed broadly.** The documents found are:
   - AES US 2026/0249471 A1: perception-guided alignment plus fastening, as a method, for any fastener.
   - Terabase US 12,539,568 B1: a machine that pushes fasteners into bracket slots to lock frames.
   - Nextpower US 2025/0202413 A1: a robot fixes the rails, with a blind rivet in the description.
   - Nextpower US 2026/0264259 A1: a rail tab is moved, then a fastening member is actuated.
   - ULC/Rosendin US 2022/0193927 A1: a robot-set bracket that also makes the electrical connection.

   These claim the method or the machine, not a fastener that has B+A+S.
6. **Bonding without an extra part, done by the structure rather than the fastener, is granted art.**
   RBI Solar/Gibraltar's US 10,432,132 B2 claims a raised edge formed from the rail that embeds in the
   frame. Unirac's US 7,780,472 B2 claims a clip with surface-disrupting contacts and expires about
   2027-03. GameChange's 2016 rivet with a star washer at one location per panel is public, published
   art.
7. **The open gap the evidence supports** is a fastener that is set from one side, needs no torque
   check, bonds by its own geometry, and **locates the module by using the frame's existing mounting
   hole or slot** rather than a feature added to the frame or rail, so that it fits several frames and
   rails (B+A+S+T+F). The nearest fences are listed under "The five closest documents" below.

## The map

"Covered" means at least one product (P-id in `products.csv`) or document (number in `patents.csv`)
claims the combination. Products are listed first. Here "S" counts a bond made by the fastener system.
"S (extra part)" means it needs a washer, a tab or a jumper.

| Combination | Covered by | How firmly |
|---|---|---|
| B + T | P16 SolarGrip, P17 Magna-Lok/Auto-Bulb, P01 NX Horizon blind rivet, P10-P13 ARaymond PowAR; US10158323B2, US12088241B2, EP3325824B1 | firmly: many products on sale, granted patents |
| B + T + S (claimed) | P01 NX Horizon ("self-grounding", mechanism unpublished), P10/P11 ARaymond (grounding "subject to conditions") | weakly: claims without published mechanism or listing |
| B + T + S (extra part) | P04 GameChange rivet + star washer (2016); US20260085708A1 (clip grounding tab, pending) | firmly (product) / pending (patent) |
| T + S (lockbolt, not B) | P14 Huck self-grounding BobTail; P05 GameChange two-piece rivet (UL 2703 sections, bond means not stated) | on sale |
| A + T | P08 FTC Cinch Clip + rail hook; EP3711158B1 (snap from above); US20260058599A1, US20260370180A1, US20250233552A1, US11988247B2, US12088241B2, US12244262B2, US20250226791A1 | firmly: granted (Enel, Nextpower clip, Array, Sarcos) and many pending |
| A + S (torqued) | P07 Array RapidClamp ("auto-alignment", "integrated electrical bond", single bolt); P02 Nextracker FS6 rail (self-locating, built-in grounding, clamps tightened) | on sale |
| A + S + T | P08 FTC Cinch Clip (claimed, no listing or claim text found) | announced only |
| B + A + T | US20260264259A1 (rail tab + fastening member, pending); US12539568B1 (machine-set push-in fastener in bracket slot); US12088241B2 (tabs into purlin slots) | partly: tied to purpose-made rails or brackets |
| B + A + S | nothing found | **open** |
| B + A + S + T | nothing found in one fastener; Nextpower's two pending applications (US20260085708A1 bond via clip + US20260264259A1 locating tab) come closest together | **open** (watch Nextpower) |
| any + F (fits several frames and rails) | B+T+F: blind rivets by grip range (P16), ARaymond Cinch references by stack (P10); robot side: AES Maximo "technology agnostic" (P19) | B+T+F covered |
| A + F | nothing found: every locating feature found is frame-specific | **open** |
| S (by the fastener, no extra part) + F | P10 ARaymond Cinch only, conditionally | weak |
| B + A + S + T + F | nothing found | **open** |

Uncovered combinations: **B+A+S**, **B+A+S+T**, **A+F** and **B+A+S+T+F**.

## The five closest documents: what to avoid, what to use

These are an engineer's readings of claim 1 only. Dependent claims and continuations can be narrower
or broader.

1. **US 2026/0085708 A1, Nextpower (pending, priority 2024-09-26).**
   - Claim 1 needs a clip base on the frame with a blind-rivet hole, a *grounding tab* on one face and a
     *rivet-retention tab* on the other.
   - Avoid a separate clip that both retains the rivet and carries a bonding tab.
   - A rivet that bonds through its own head or sleeve geometry, with no clip, falls outside claim 1 as
     published. Watch the prosecution for continuations.
2. **US 11,988,247 B2, Nextpower, ex-Nextracker (granted, to about 2040-06; also ES3008188T3,
   US12366261B2).**
   - Claim 1 needs a clip with a top plate and two side walls, each with a slot, a recess and a locking
     member at its lower end.
   - Avoid U-shaped sheet clips with slotted, latching side walls.
   - An axisymmetric blind fastener is outside the claim.
3. **US 12,088,241 B2, Array (granted, to about 2041-09).**
   - Claim 1 needs a screwless clip of continuous sheet in a *W profile* whose upturned locking tabs
     enter slots in the purlin flange.
   - Avoid W-profile spring clips that latch in rail slots.
   - Locating from the frame's own hole with a fastener body, not a spring sheet, is outside the claim.
4. **US 10,158,323 B2, SunPower, now Nextpower (granted 2018, priority 2016-09-01, to about 2036-37).**
   - Claim 1 is a one-piece clip whose toe sits under the strut wall, whose necks pass through *aligned*
     strut and frame-flange holes, and whose legs reach out to the strut *sidewall*.
   - Avoid legs that bear on the rail sidewall.
   - The push-through-aligned-holes idea is old (2016). A fastener that locates the holes itself, rather
     than needing them pre-aligned, is a different act.
5. **US 2026/0264259 A1 and US 2026/0058599 A1, Nextpower (pending, priorities 2025-03-10 and
   2024-08-22).**
   - The first claims moving a tab on the rail against the frame, then actuating a fastening member
     through frame and tab.
   - The second claims frame slots engaging a fixed pin and a sliding, lockable pin on the rail.
   - Both locate by **features added to the rail**. Avoid a moving rail tab or a sliding lock pin.
   - Locating by the fastener itself, in the frame's existing slot, on an unmodified rail hole, avoids
     both as published.

Free to use: published, expired or lapsed art, read the same way.

- **Expired:** DE 20 2010 017 260 U1, a conductive sleeve (blind) fastener from Alcoa/Howmet aerospace,
  expired 2020.
- **Lapsed (abandoned):** US 2022/0271706 A1, Array's snap-lock interlock.
- **Lapsed (PCT phase ended):** WO 2023/287923 A1, Array's automated attachment.
- **Published products since 2016 and before, which can no longer be patented by others:** GameChange
  rivet + star washer bonding (2016), and blind oversize rivets on NX Horizon (2015-16).
- **Expiring:** Unirac US 7,780,472 B2 (surface-disrupting bonding contacts on a clip) runs to about
  2027-03-05.

## Outside solar (R5, 6 documents)

The six rows marked `outside solar` in `patents.csv`:

| Document | Assignee | Status | What could transfer |
|---|---|---|---|
| DE202010017260U1 | Alcoa / Howmet | expired | Bonding through the joint: a sleeve fastener made for conductivity |
| US9939004B2 | Howmet | granted | Conforming seals (lightning and sealing art) |
| US20240133409A1 | Howmet | pending | A blind fastener (sleeve and core bolt) |
| EP3325824B1 | Kwikbolt | granted | A high-tolerance removable blind fastener: resilient legs that expand behind the work, taking up hole tolerance |
| CN109899347A | Böllhoff | in its family, granted | A tolerance-compensating sleeve that takes up a gap |
| CN111771065B | Full Speed Fastening Systems | granted | Locating fasteners |

Only DE202010017260U1 is free. The others suggest ways to locate in an oversize hole or to bond
through the joint, and none of them is claimed for PV.

## Method and limits

- **Patent searches.** Patent searches ran on Google Patents with full text, CPC classes (F24S25/63,
  H02S20/30, F16B19) and assignee filters. The assignee filters covered Nextracker and Nextpower,
  GameChange, Array, FTC Solar, Terabase, Sarcos/Palladyne, AES, Built Robotics, Charge Robotics,
  Rosendin, Howmet, SFS, ARaymond and others, in about 38 queries.
- **Claim text.** Claim text was read from each document's Google Patents page.
- **Translated abstracts.** Three non-English or PCT documents were read from the abstract only:
  ES3008188T3 from the translated abstract, and WO2026161270A1 and WO2023287923A1 from the abstract.
  DE202010017260U1 and CN111771065B were read from the title only. This is said in each row.
- **Status.** Status is Google's IFI reading, which Google itself calls "an assumption". Expiry dates
  are Google's "anticipated expiration" where it gives one.
- **Rate limiting.** Google Patents rate-limited this machine twice, for about an hour each time.
  Espacenet, Justia, FreePatentsOnline, USPTO image PDFs and Patentscope all refused automated reads.
  Coverage of non-English (CN, KR, JP, DE) documents is therefore thin. No CN or JP tracker-maker
  patents (Arctech, Trina, Soltec, PVH) were read.
- **Products.** Products were read from makers' datasheets where these could be downloaded:
  ARaymond, Array, Trina, DOE, and the Matrix/Howmet white paper. Where a maker's page refused
  automated reads, products were read from trade press or search summaries. The `source_kind` and
  `confidence` columns say which. No UL Product iQ listing was checked, so listing columns give only
  what makers state.
- **Not found** (absence of evidence, not evidence of absence):
  - a datasheet for FTC's Cinch Clip;
  - how Nextracker's swaged fasteners bond;
  - any module-to-rail fastener from Soltec, Arctech, PVH or Trina's trackers that is not torqued.
