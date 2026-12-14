# Listings: which blind or screwless module fasteners are listed as bonding by themselves

This page checks whether the products in 703's map (`research/prior-art/`) have a UL 2703 or UL 3703
listing, or an equivalent (ETL, CSA, TÜV), that covers the module bond. For each, it records what the
record or manual names as the bonding means and on what conditions. All sources were read on
**2026-12-14**. This is an engineer's reading. It is not a compliance or legal view.

- `listings.csv`: 16 rows. 14 cover the R1 products (P01, P04, P05, P07, P08, P10-P14, P16, P17).
  P01 has two rows (module joint and blind rivets) and P12 has two (PowAR Slot FS6 and PowAR Snap S).
  The other 2 rows are R3 finds. Each row gives the listing status, body, number and date, the
  bonding means, whether the part bonds by itself, the conditions, the source, the kind of source,
  and the sources tried.
- `listings_test.py` checks that every R1 product has a row and that the required fields are filled.

## Answer

**No.** No fastener that is set from one side with no torque check was found **listed** as bonding a
module frame by itself. Three facts settle it:

- **Nextracker NX Horizon.** The module joint is not blind. Canadian Solar's manual names the bonding
  hardware for NX Horizon as a "1/4-in collar and 1/4-in pin", a swaged lockbolt (BobTail type) set
  from both sides. This fastener does bond by itself, with no washer, under a system UL 3703 / UL 2703
  listing. NX Horizon's blind oversize rivets join torque tubes, not modules.
- **GameChange rivets.** The 2016 blind rivets were ETL/UL 2703 tested, but the bond is a separate
  star washer at one rivet per module. The 2025 rivet is a two-piece pin and collar, and its bonding
  means is not stated.
- **ARaymond PowAR clips.** All of them are one-sided, screwless clips that the maker calls
  "fastening & grounding". Cinch, Wedge FS7 and Slot FS6 are not listed: grounding is "subject to
  conditions" the customer must test, or was tested only in ARaymond's own test centre.

**The nearest case is ARaymond's PowAR Snap S / 90B.** The maker's datasheet says it "conforms to UL
2703 (Ed. 2015)", including bonding sections 22.1a and 22.1b. A distributor says "UL recognized to
UL 2703 sections 17, 18 and 22". No file number or record was reached. It is also an edge clip on
the frame's lip that fits frame walls of 1.5-2.2 mm, lips of 16 mm or more and 41 mm strut. It does
not pass through a hole and does not locate the module.

FTC Solar's Cinch Clip is not settled. The Pioneer system lists UL 2703 and UL 3703, and the clip
is said to "secure and bond", but no record or manual naming the clip as the bonding means was
reached, and whether it is set from one side is unpublished.

## What this does to 703's uncovered combinations

| Combination | Before (703) | Now | Evidence |
|---|---|---|---|
| B + T + S (by the fastener itself) | weakly covered by makers' words | **still weak, now with one UL 2703 bonding claim**: PowAR Snap S. It is maker-declared with no record reached, and is an edge clip rather than a through-hole fastener. NX Horizon drops out because its listed self-bonding joint is a two-sided lockbolt. | L01, L06 |
| **B + A + S** | open | **stays open** | No listed product has all three. The near misses are PowAR Slot FS6 ("easy panel alignment" in Series 6's own slot; bonding not listed, maker-tested to IEC) and FTC Cinch Clip (alignment comes from the rail hook; clip bond and one-sidedness unconfirmed). |
| **B + A + S + T** | open | **stays open** | Same two near misses. Both are frame- or rail-specific and neither has a listed fastener bond. |
| **B + A + S + T + F** | open | **stays open** | Every bonding clip found is tied to one frame family (Series 6, Series 7) or to a lip and strut envelope (Snap S, Cinch references). None locates the module. |

How sure this is: **medium**. The certification directories (UL Product iQ, UL SPOT, CSA, Intertek,
TÜV Certipedia) all refused automated reads, so no record was read directly. The answer rests on
makers' manuals, datasheets and module makers' manuals, which name the bonding hardware. Two things
would change it:

- FTC's Pioneer installation manual naming the Cinch Clip as the sole bonding means, if the clip
  is also set from one side. That would make it B+A+S+T on one rail.
- A UL record for PowAR Snap with a bonding scope.

## Method and limits

- **Directories.** UL Product iQ returned HTTP 403, UL SPOT 403, and CSA's directory 403 with a
  captcha. Intertek's Directory of Building Products answered "verify you are human" on search, and
  its organisation list holds no tracker or racking maker, so its electrical (ETL) listings are not
  there. TÜV Certipedia returned 503. Each refused source was recorded once and not retried.
- **Manuals.** Makers' manuals came from public hosts: permitting appendices, module makers' manuals
  (Canadian Solar's Annex B lists approved bonding hardware per racking system) and First Solar's
  partner documents. ftcsolar.com refused PDFs (403). Scribd copies of Nextracker's manual did not
  load. The ARaymond 2023-2024 brochures and GameChange's 2016 release pages returned 404.
- **Search summaries.** Some rows rest on a search engine's summary of a page that could not be
  fetched. `source_kind` says "via search summary" where so.
- R4 (a CN patent search) was not done.
