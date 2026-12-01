---
name: convert-currency
description: Converts amounts using historical ECB euro reference rates for a requested date, with fallback to prior publication days. Use it when asked to convert money on a past date.
---

# Convert currency

## Task

Given an amount, a source currency, a target currency, and a requested date, convert the amount using the historical ECB euro reference rates supplied for the case. If conversion is impossible, say which reason applies.

## Amount check

- Trim surrounding spaces from the amount.
- The amount must be written as a nonnegative decimal number using digits: a whole number, or a decimal point with digits on both sides.
- If not, the result is `invalid_amount`. Stop.

## Currency matching

- Match the source currency first, then the target currency.
- A currency can be given as an ISO code or an English name. Matching is case-insensitive, ignores accents, and accepts common plurals.
- If the source currency matches nothing, the result is `no_such_currency`.
- If it matches more than one currency, the result is `ambiguous_currency`.
- Do the same for the target currency only after the source currency has matched exactly one currency.

## Date and rate day

- Check that the requested date is a real calendar date. If not, the result is `invalid_date`.
- Check that the requested date lies within the period covered by the supplied snapshot. If not, the result is `date_out_of_range`.
- The rate day is the publication day on which the rates should be read.
- If the requested date is a publication day, it is the rate day.
- Otherwise, look at the four calendar dates before the requested date and take the latest one that is a publication day.
- If none of those five dates is a publication day, the result is `date_out_of_range`.

## Rates and conversion

- On the rate day, every currency has either a rate expressed as units of that currency per one unit of the base currency, or no published rate.
- The base currency always has rate 1.
- If either the source currency or the target currency has no published rate on the rate day, the result is `no_rate`. Do not look for an earlier rate for that currency.
- Otherwise, convert using:
  converted amount = amount × target rate ÷ source rate
- Round the converted amount to two decimal places. When the third decimal is exactly 5, round up.
- For a successful conversion, report the source and target ISO codes, the rate day as `YYYY-MM-DD`, and the rounded amount.
- For any non-converted outcome, leave the currency codes, rate day, and converted amount blank.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "status": "<one of converted, invalid_amount, no_such_currency, ambiguous_currency, invalid_date, date_out_of_range, no_rate>",
  "from_currency": "<the ISO code of the from currency; empty unless status is converted>",
  "to_currency": "<the ISO code of the to currency; empty unless status is converted>",
  "rate_date": "<latest ECB publication date on or before the requested date; YYYY-MM-DD, or empty unless converted>",
  "converted": "<the converted amount, rounded half up, with exactly 2 decimal places; empty unless status is converted>"
}
```

Its fields:

- `status` (one of `converted`, `invalid_amount`, `no_such_currency`, `ambiguous_currency`, `invalid_date`, `date_out_of_range`, `no_rate`): converted
- `from_currency` (text): The ISO code of the from currency; empty unless status is converted
- `to_currency` (text): The ISO code of the to currency; empty unless status is converted
- `rate_date` (text): Latest ECB publication date on or before the requested date; YYYY-MM-DD, or empty unless converted
- `converted` (text): The converted amount, rounded half up, with exactly 2 decimal places; empty unless status is converted
