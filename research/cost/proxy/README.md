# Published proxies for the modified-head premium (719)

**Answer: the public data cannot settle the premium; its proxies span 0.85-1.80x the stock rivet
(31 same-family pairs, median 1.11x), and the 1.24-1.56x limit lies inside that span.** A
countersunk head on a *structural* blind rivet (Magna-Lok, Monobolt, Stavex, M-Power, P-Power) sells
at **0.85-1.15x** its dome head (15 pairs, median 1.01x): every one under 1.24x. A *larger* head on
standard open-end rivets sells at **1.40-1.80x** its dome head (8 pairs, median 1.65x): all over
1.24x and 6 of 8 over 1.56x. Every proxy is a catalogue variant already made in volume, so each is a
floor for a new head made for one buyer at 60,000 a year; the nearest physical analogue (more metal
in a bigger, shaped head) is the 1.40-1.80x group. So ~1.5x is plausible but not shown, under 1.24x
is what a mature structural variant costs and not what a new one is known to cost, and only a
maker's quote settles it. At 10 MW central the one-part special keeps a margin at the structural
median (+0.028 USD a fastener at 715's die) and loses it at the large-head median (-0.050; -0.010 at
the sourced 514 USD die).

## Method

- Prices were read on 2026-12-14 from sellers' own pages (`sources.csv`, 73 rows: part, head, size,
  grip, material, quantity, list price and its unit, unit price, currency, seller, URL, date, kind).
  Proxy 1 is 70 of them: Zygology (UK, Stanley/Avdel distributor; price per 100 or 1,000 at a stated
  pack, ex VAT) and Austin Hardware (US, Huck distributor; MSRP each).
- A pair is one seller, one family, one diameter, one material and one pack size; the variant is a
  countersunk, large or extra-large head, the stock part the dome (protruding) head. Standard-rivet
  pairs are the same length (grips equal or within 3 mm). Structural pairs differ in length code because the catalogue
  does: where two dome lengths bracket the variant's grip their mean stands for the stock part (ours;
  rows named in the table below). Premium = variant unit price / stock unit price.
- Each group's low / median / high premium is run through `premium.py` (716, import only) for the
  10 MW (60,000 a year) central margin of `1p-published` against the T = 2 s limit (0.215 USD).
- Run: `python3 -I research/cost/proxy/proxy.py` (output below, held by `proxy_test.py`).

## Output

```
73 prices in sources.csv; 31 same-family head-variant pairs (proxy 1)
limit at 10 MW central (716): 1.24x (715 die) / 1.56x (sourced die 514 USD)

(1) Premium by pair, variant / stock unit price
  L1  1L   1.398  rows Z40,Z52
  L2  1L   1.408  rows Z42,Z53
  L3  1L   1.567  rows Z42,Z54
  L8  1L   1.585  rows Z62,Z63
  L4  1L   1.706  rows Z55,Z56
  L7  1L   1.709  rows Z60,Z61
  L5  1L   1.712  rows Z57,Z58
  L6  1L   1.797  rows Z57,Z59
  N4  1n   0.982  rows Z42,Z43
  N7  1n   1.085  rows Z48,Z49
  N3  1n   1.091  rows Z40,Z41
  N2  1n   1.103  rows Z38,Z39
  N1  1n   1.123  rows Z36,Z37
  N8  1n   1.159  rows Z50,Z51
  N6  1n   1.197  rows Z46,Z47
  N5  1n   1.224  rows Z44,Z45
  S8  1s   0.853  rows Z15,Z16
  S11 1s   0.956  rows Z23,Z24,Z25
  S10 1s   0.980  rows Z20,Z21,Z22
  S12 1s   0.988  rows Z26,Z27,Z28
  S1  1s   0.988  rows M1,M2,M3
  S13 1s   0.989  rows Z29,Z30,Z31
  S9  1s   0.996  rows Z17,Z18,Z19
  S3  1s   1.005  rows Z2,Z4
  S14 1s   1.019  rows Z32,Z33
  S2  1s   1.039  rows Z1,Z2,Z3
  S4  1s   1.083  rows Z5,Z6,Z7
  S15 1s   1.105  rows Z34,Z35
  S7  1s   1.116  rows Z12,Z13,Z14
  S6  1s   1.135  rows Z9,Z10,Z11
  S5  1s   1.150  rows Z6,Z8

(2) Spread and 10 MW central margin (USD a fastener; limit 0.215) at low / median / high
  group                                 n    low  median   high            margin, 715 die        margin, sourced die
  1s structural, dome -> countersunk   15   0.85    1.01   1.15   +0.047 / +0.028 / +0.011   +0.087 / +0.068 / +0.050
  1n standard, dome -> countersunk      8   0.98    1.11   1.22   +0.031 / +0.015 / +0.002   +0.071 / +0.055 / +0.041
  1L standard, dome -> large head       8   1.40    1.65   1.80   -0.020 / -0.050 / -0.068   +0.020 / -0.010 / -0.029
  1 all of proxy 1                     31   0.85    1.11   1.80   +0.047 / +0.016 / -0.068   +0.087 / +0.056 / -0.029
  pairs at or under 1.24x: 23 of 31; at or under 1.56x: 25 of 31
```

## The proxies and how close each is

| proxy | pairs | premium | how close to "a maker cold-heads a modified head on its stock body for 60,000 a year" |
|---|---|---|---|
| 1s structural, dome -> countersunk | 15 | 0.85-1.15 (median 1.01) | Closest family: the same body and lock, a different head die. But a countersunk head is a mature catalogue line made in volume with its die long paid for, and it uses no more metal than the dome. A floor, not an estimate. |
| 1n standard, dome -> countersunk | 8 | 0.98-1.22 (median 1.11) | Same head change on a cheaper, simpler rivet (0.012-0.042 GBP each); the head is a larger share of its cost, so it shows a premium the structural lines do not. Same weakness. |
| 1L standard, dome -> large / extra-large head | 8 | 1.40-1.80 (median 1.65) | Nearest in kind: a bigger head with more metal, sold in smaller numbers than the dome. Weakness: on a 0.016-0.084 GBP rivet a head is a larger share of the price than on a ~0.33 USD structural rivet, and resale prices carry the distributor's slower stock turn for a less popular part. |
| 2 offshore marketplace listings | 0 | none | No usable pair. Listed prices are placeholders: Bolnut's "custom large flange" rivet and its hex and titanium bolts all list at US$0.10 (O4); Wacom's custom bulb rivet lists below its standard rivet (O5, O6); Kseet's earth-tab bonding rivet (US$0.60, O3) has no like stock part from that seller. |
| 3 trade press, cost guides | 0 | none | No published multiple found in two searches of trade and supplier pages. TFG USA (2025-12-15) and Specialty Bolt say specials cost more than standards, with no figure; cold-forming suppliers say tooling makes small batches dear, with no figure. |

Weaknesses common to all: distributor resale prices, not makers' prices to an OEM at 60,000 a
year; one seller each (Zygology for 30 of 31 pairs); a variant's price reflects how many of it are
sold as much as what its die costs. Seller spread dwarfs head spread: Ram Products lists the same
MGLP-R8-6 as Austin Hardware at 3.0x the price (M4 vs M1).

## What would settle it

A quote for a modified-head 1/4 in structural blind rivet at 60,000 a year, with the stock part's
price and any tooling charge on the same quote (contacting a maker needs the owner, 716). Makers
whose published terms fit that order best:

- **Rivmate**: publishes a 50,000 minimum for custom structural rivets (716, P-sources): 60,000 a
  year clears it.
- **Stanley Engineered Fastening (Avdel)**: sells Monobolt in dome and countersunk at 0.85-1.15x
  (pairs S2-S8) and offers cold-formed specials; the family whose head variants are already priced
  alike.
- **Howmet (Huck)**: Magna-Lok, the stock body of 715's design; its countersunk sells at 0.99x the
  protruding head (S1).
- An offshore structural-rivet maker with a low minimum, e.g. **Kseet** (Hemlok-type at US$0.09,
  minimum 1,000, O1), for the offshore route (716's S10 holds to 2.19x).
