---
name: price-parcel
description: Prices a USPS Ground Advantage retail parcel between two ZIP codes, or says why it cannot be mailed. Use it when postage for a parcel is needed.
---

# Price parcel

## Work from the message

Use only the values in the message. Trim surrounding spaces from dimensions and weight. A number with a decimal point must have digits before and after the point. Use your own shell or Python for arithmetic; keep full precision until the final money amount is rounded to cents.

## Decide the result in order

Apply the first applicable result:

1. Invalid parcel: any side or weight is not a positive decimal number as above.
2. Invalid ZIP: either ZIP code is not a valid USPS ZIP code.
3. No zone: the valid ZIP codes have no zone.
4. Too heavy: the weight exceeds the maximum weight.
5. Too large: length plus girth exceeds the maximum length plus girth.
6. Otherwise price the parcel as below.

## Zone

Use the zone given for the two ZIP codes. If the weight is less than one pound, use the under-one-pound zone; otherwise use the regular zone.

## Oversized parcels

Length is the longest side. Girth is twice the sum of the other two sides. If length plus girth is over the oversized threshold, use the oversized price for the zone. No surcharges apply. Go to Total.

## Non-oversized price

For all other parcels:

- Round each side up to the next whole inch. Multiply the three rounded values.
- If that product is over the dimensional volume threshold, the dimensional weight is that product divided by the dimensional divisor, rounded up to the nearest whole pound, but no more than the maximum weight. Otherwise the dimensional weight is zero.
- The billed weight is the larger of the actual weight and the dimensional weight.
- Find the first rate tier whose maximum weight is at least the billed weight. Use the price listed for that tier in the parcel's zone.

## Surcharges

For non-oversized parcels, add surcharges after choosing the price:

- If the longest side is over the high length threshold, add that surcharge. Otherwise, if it is over the low length threshold, add that surcharge.
- If the three sides, each rounded to the nearest whole inch with halves rounded up, multiply to more than the volume surcharge threshold, add the volume surcharge.
- Add each applicable surcharge once.

## Total

Add the parcel price and every applicable surcharge amount. Round the result to the nearest cent. For an oversized parcel, round the oversized price to the nearest cent.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "status": "<one of priced, invalid_parcel, invalid_zip, no_zone, too_heavy, too_large>",
  "zone": <a whole number: the zone the parcel is priced at, 1 to 9; 0 unless status is priced>,
  "tier": "<the rate table tier the parcel is priced at>",
  "postage": "<the tier's price in the zone, in dollars with cents>",
  "surcharges": [
    {
      "fee": "<one of length_over_22_in, length_over_30_in, volume_over_2_cu_ft>",
      "amount": "<the fee in dollars with cents>"
    }
  ],
  "total": "<the postage plus every surcharge, in dollars with cents>"
}
```

Its fields:

- `status` (one of `priced`, `invalid_parcel`, `invalid_zip`, `no_zone`, `too_heavy`, `too_large`): the first applicable result from the order above
- `zone` (whole number): The zone the parcel is priced at, 1 to 9; 0 unless status is priced
- `tier` (text): The tier's name exactly as the rate table writes it, such as `4 oz`, `15.999 oz` or `3 lb`; `oversized` for an oversized parcel; empty text unless priced
- `postage` (text): The tier's price in the zone (or the oversized price), with exactly two decimals and no dollar sign, such as `9.70`; empty text unless priced
- `surcharges` (list): Every nonstandard fee that applies, each once; empty unless priced
  - `fee` (one of `length_over_22_in`, `length_over_30_in`, `volume_over_2_cu_ft`): the surcharge's name
  - `amount` (text): The fee with exactly two decimals and no dollar sign
- `total` (text): The postage plus every surcharge, with exactly two decimals and no dollar sign; empty text unless priced

List `surcharges` in the order length surcharge first, then the volume surcharge.
