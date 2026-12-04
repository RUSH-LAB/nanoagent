---
name: calculate-ratio
description: Calculates a financial ratio from company facts, normalizing units and rounding to two decimals. Use it when asked for current ratio or return on assets.
---

# Calculate ratio

## Your task
You will receive plain-English facts about a company's finances and be asked to calculate one specific ratio for a target fiscal year: current ratio or return on assets percent. Use the facts as given; you may use a shell or Python to help.

## Choose the formula
- Current ratio = current assets at the end of the target fiscal year ÷ current liabilities at the end of the target fiscal year.
- Return on assets percent = net income for the full target fiscal year ÷ ( (total assets at the end of the previous fiscal year + total assets at the end of the target fiscal year) ÷ 2 ) × 100.

## Find the required facts
Locate the fact that names the correct company, fiscal year, and metric. Treat a "year-end instant" amount as a balance at that point in time and a "full fiscal year" amount as the value for that entire year.

For current ratio, the required facts are:
- current assets at the end of the target fiscal year
- current liabilities at the end of the target fiscal year

For return on assets percent, the required facts are:
- net income for the full target fiscal year
- total assets at the end of the previous fiscal year
- total assets at the end of the target fiscal year

## Normalize values
Each fact has a scale: units, thousand, or million. Multiply the stated amount by 1, 1,000, or 1,000,000 respectively so every value is in plain currency units. Keep full precision; do not round any intermediate amount.

Write a normalized value as text: the exact product, with no thousands separators and no exponent, keeping exactly as many decimal places as the stated amount has (a stated amount of 12.50 thousand becomes `12500.00`, a stated amount of 7 million becomes `7000000`, a stated amount of -3 million becomes `-3000000`).

## Decide the result
- If any required fact is missing, or the facts are not all in the same currency, mark the result as `missing_components`, leave the list of required values empty, and leave the numeric result empty.
- If the denominator is not positive, mark the result as `undefined_denominator`, include all required values in formula order, and leave the numeric result empty.
  - For current ratio, the denominator is normalized current liabilities.
  - For return on assets percent, the denominator is the average of the two normalized total-asset values.
- A negative net income is valid; do not treat it as missing or undefined.
- Otherwise, mark the result as `calculated`.

## Calculate and round
Use the exact normalized values. Do not round intermediate steps. Round only the final numeric result to two decimal places using ROUND_HALF_UP (ties go away from zero). For return on assets percent, multiply by 100 before rounding. For current ratio, do not multiply by 100.

## Value order
When required values are included, list them in the same order as the formula:
- Current ratio: current assets, then current liabilities.
- Return on assets percent: net income, previous-year-end total assets, then target-year-end total assets.

For each included value, give the metric name exactly as the fact writes it (such as `Total assets`, with only its first letter capitalized), the fact's fiscal year label (such as `FY2023`), the fact's identifier, the normalized value as text, and the fact's currency code.

An empty list of required values is `[]`, and an empty numeric result is the empty text `""`. A calculated result is text with exactly two decimals, such as `1.50` or `-4.17`.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "status": "<one of calculated, missing_components, undefined_denominator>",
  "components": [
    {
      "metric": "<required metric>",
      "fiscal_year": "<exact component period>",
      "source_id": "<supporting source ID>",
      "normalized_value": "<value normalized to currency units>",
      "currency": "<component currency>"
    }
  ],
  "ratio_value": "<two-decimal ratio, or empty unless calculated>"
}
```

Its fields:

- `status` (one of `calculated`, `missing_components`, `undefined_denominator`): calculated, missing_components, or undefined_denominator
- `components` (list): Exact required components in documented order
  - `metric` (text): Required metric
  - `fiscal_year` (text): Exact component period
  - `source_id` (text): Supporting source ID
  - `normalized_value` (text): Value normalized to currency units
  - `currency` (text): Component currency
- `ratio_value` (text): Two-decimal ratio, or empty unless calculated
