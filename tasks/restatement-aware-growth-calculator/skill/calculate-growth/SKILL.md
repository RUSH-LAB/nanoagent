---
name: calculate-growth
description: Calculates annual revenue growth between two fiscal years from filings published by a cutoff. Use when asked for a company's year-over-year revenue change.
---

# Calculate growth

## Job

You are given a case in plain English: one company, the earlier fiscal year, the later fiscal year, the cutoff date, and a set of filings. Each filing has a source identifier, a published date, a type (original or amended), a revenue amount, a currency, and a scale. Work from the data in the case. You may use your own tools, such as a shell or Python, for arithmetic.

## Choosing filings

- Use only filings with a published date on or before the cutoff date. Never use a filing published after the cutoff.
- For each requested fiscal year, select the filing for that company and fiscal year with the latest published date on or before the cutoff.
- The filing type does not determine selection by itself: an amended filing wins only because its published date is later.
- If no filing exists on or before the cutoff for either requested fiscal year, the outcome is missing evidence.
- Keep the fiscal years in the order stated: the earlier fiscal year is the base, and the later fiscal year is the comparison. Do not reorder them by revenue or by filing date.

## Normalizing revenue

- Read the revenue amount, currency, and scale from the two selected filings.
- If the two selected revenues are in different currencies, the outcome is missing evidence.
- If they are in the same currency, convert each amount to ordinary currency units:
  - thousand: multiply by 1000
  - million: multiply by 1,000,000
- Multiply exactly, as decimals, and keep exactly the decimal places the reported amount has: an amount reported with two decimals keeps two decimals (trailing zeros included) after scaling, and a whole-number amount stays a whole number. Do not add, drop or round decimal places.
- Write normalized values as plain decimal numbers, with no thousands separators and no scientific notation.

## Calculating growth

- Let earlier be the normalized revenue for the earlier fiscal year, and later be the normalized revenue for the later fiscal year.
- If earlier is zero or negative, the base is undefined. Keep the two source identifiers, both normalized values, and the shared currency, but leave the growth percentage empty.
- Otherwise, growth percentage = (later - earlier) / earlier * 100.
- The undefined-base check applies only to earlier. A zero or negative later value still uses the formula normally.
- Round the growth percentage to two decimal places using decimal ROUND_HALF_UP, meaning ties round away from zero. Show exactly two decimal places.

## Outcomes

- Calculated: both selected filings exist, the currencies match, and the earlier normalized value is positive.
- Missing evidence: either a filing is unavailable for one of the fiscal years, or the two selected revenues use different currencies.
- Undefined base: both selected filings exist, the currencies match, and the earlier normalized value is zero or negative.

Every case falls into exactly one of these outcomes.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "status": "<one of calculated, missing_evidence, undefined_base>",
  "earlier_source_id": "<selected earlier source, or empty when evidence is missing>",
  "later_source_id": "<selected later source, or empty when evidence is missing>",
  "earlier_value": "<earlier revenue normalized to currency units>",
  "later_value": "<later revenue normalized to currency units>",
  "currency": "<shared currency, or empty when evidence is missing>",
  "growth_percent": "<two-decimal percentage, or empty unless calculated>"
}
```

Its fields:

- `status` (one of `calculated`, `missing_evidence`, `undefined_base`): calculated, missing_evidence, or undefined_base
- `earlier_source_id` (text): Selected earlier source, or empty when evidence is missing
- `later_source_id` (text): Selected later source, or empty when evidence is missing
- `earlier_value` (text): Earlier revenue normalized to currency units
- `later_value` (text): Later revenue normalized to currency units
- `currency` (text): Shared currency, or empty when evidence is missing
- `growth_percent` (text): Two-decimal percentage, or empty unless calculated
