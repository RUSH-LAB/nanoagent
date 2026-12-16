---
name: price-ground-advantage
description: Work out USPS Ground Advantage retail postage for parcels from the USPS price table and the origin's zone chart, or say why a parcel cannot be priced.
---

# Pricing USPS Ground Advantage retail parcels

The person ships parcels by USPS Ground Advantage at retail (counter) prices from one origin ZIP code and wants the
postage for each. They give the parcels (in the message or in a file: an order or name, the ship-to ZIP code, the
weight in pounds and three sides in inches) and two files from USPS:

- `prices.csv`: the Ground Advantage retail price table. Each row is a weight tier, `Weight Not Over` (`4 oz`,
  `8 oz`, `12 oz`, `15.999 oz`, then whole pounds `1` to `70`; 16 ounces to the pound), with the price in each of
  zones 1 to 9. The last row, `Oversized`, is the oversized price in each zone.
- `zone_chart.csv`: USPS's domestic zone chart for the origin's 3-digit ZIP prefix. Rows whose `ZIP Codes` are
  3 digits (or a range like `010---045`) give the zone to every destination with that prefix. A `*` or `+` after a
  zone does not change it. Rows with 5-digit ZIP codes are exceptions that replace the prefix's zone for those ZIP
  codes: with no `Mail Service`, for every parcel; with `USPS Ground Advantage (< 16 oz.)`, only for a parcel
  under 1 pound; with `Priority Mail service`, never (that is another service).

Work with exact decimals and round only at the end.

## Each parcel, in order

The first check that applies decides:

1. **invalid_parcel**: the weight or a side is not a number above zero (digits, with at most one decimal point).
2. **invalid_zip**: a ZIP code is not 5 digits, or ZIP+4 (`12345-6789`, priced by its first five digits).
3. **no_zone**: the chart has no row for the destination's 3-digit prefix.
4. **too_heavy**: over 70 lb.
5. **too_large**: length plus girth over 130 inches. The length is the longest side, whichever order the sides are
   listed in; the girth is twice the sum of the other two sides.
6. Otherwise price it.

## The price

- **Zone**: the chart's zone for the destination; for a parcel under 1 pound, the under-1-pound exception if one
  covers the ZIP code.
- **Oversized**: length plus girth over 108 inches (and at most 130): the oversized price in the zone, and nothing
  else, no dimensional weight and no fees.
- **Otherwise**:
  - Dimensional weight: round each side up to the next whole inch and multiply. If that is over 1,728 cubic inches,
    divide by 139 and round up to a whole pound, at most 70; otherwise there is none.
  - The billed weight is the larger of the actual and dimensional weights. The price is the zone's price in the
    first tier whose weight is at least the billed weight (a parcel of exactly 12 lb is in the 12 lb tier).
  - Add a nonstandard fee of $4.50 when the length is over 22 inches but not over 30, or $10.00 when it is over 30
    (one or the other). Add $21.00 more when the three sides, each rounded to the nearest whole inch (halves round
    up), multiply to over 3,456 cubic inches (2 cubic feet).
  - The postage is the price plus the fees.

## Output format

Explain briefly, then end your reply with `<answer>` on a line of its own, one line per parcel in the order given,
then `</answer>` on a line of its own. Each line is the parcel's order number or name, written as one word as the person
gives it (a parcel they give no number or name is named by its ship-to ZIP code as they wrote it), a space, then its postage in dollars
with two decimals and no `$`, or, when it cannot be priced, the check that stopped it: `invalid_parcel`,
`invalid_zip`, `no_zone`, `too_heavy` or `too_large`. For example:

```
<answer>
1001 23.80
1002 too_heavy
</answer>
```
