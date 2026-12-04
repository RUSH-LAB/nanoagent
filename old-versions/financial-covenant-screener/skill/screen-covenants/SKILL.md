---
name: screen-covenants
description: Screens companies against leverage and interest coverage thresholds, classifying each as pass, fail, or insufficient data. Use it when asked to evaluate covenant compliance from financial facts.
---

# Screen covenants

## Job

Screen each requested company using the financial facts supplied in the prompt. For each company, determine the leverage outcome, the interest coverage outcome, the company-level outcome, and the overall outcome, along with the supporting source IDs and reason codes.

## Facts and units

- Use only the facts for the company being screened, in the same fiscal year and same currency as the screening request. Ignore facts from other years or currencies.
- Each fact has a source ID. A fact is available when a value for that item exists for that company in the correct year and currency.
- If a fact value is given with a unit scale such as thousand or million, convert it to whole units before calculating: thousand means multiply by 1,000; million means multiply by 1,000,000.
- You may use a calculator, shell, or Python for arithmetic; the facts in your prompt are the only data source needed.

## Covenant calculations

For each company:

- Leverage = debt / EBITDA.
  - It passes only if the exact leverage value is less than or equal to the maximum allowed leverage threshold.
  - Its source-ID order is: debt source ID first, then EBITDA source ID. Omit any missing source ID.
- Interest coverage = EBIT / interest expense.
  - It passes only if the exact interest coverage value is greater than or equal to the minimum required interest coverage threshold.
  - Its source-ID order is: EBIT source ID first, then interest expense source ID. Omit any missing source ID.

Use exact decimal arithmetic for all comparisons. Do not compare rounded values. Round only the displayed value of an evaluable ratio to two decimal places, using half-up rounding (`ROUND_HALF_UP`). If a covenant is unevaluable, its displayed ratio is empty.

## Evaluability and reason codes

A covenant is unevaluable when a required fact is missing or when the relevant denominator is not positive.

Leverage reason codes, in order:

- missing debt -> `missing_debt`
- missing EBITDA -> `missing_ebitda`
- nonpositive EBITDA -> `nonpositive_ebitda`
- evaluable leverage over the threshold -> `leverage_exceeds_maximum`

Interest coverage reason codes, in order:

- missing EBIT -> `missing_ebit`
- missing interest expense -> `missing_interest_expense`
- nonpositive interest expense -> `nonpositive_interest_expense`
- evaluable coverage below the threshold -> `coverage_below_minimum`

Include every applicable reason code for a company, not just the deciding one. Put all leverage reason codes before all coverage reason codes. Do not add a reason code for a passing covenant.

## Outcome rules

Covenant status:

- `pass` when evaluable and it meets its threshold.
- `fail` when evaluable and it fails its threshold.
- `unevaluable` when a required fact is missing or the denominator is not positive.

Company outcome:

- `fail` if any evaluable covenant fails.
- otherwise `insufficient_data` if either covenant is unevaluable.
- otherwise `pass`.

Overall outcome:

- `fail` if any company outcome is `fail`.
- otherwise `insufficient_data` if any company outcome is `insufficient_data`.
- otherwise `pass`.

## Ordering and duplicates

- Keep companies in the same order they are listed in the prompt.
- If the same company appears more than once, include only its first occurrence.
- Use the exact source IDs, status values, and reason codes as supplied/shown above.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "overall": "<one of pass, fail, insufficient_data>",
  "companies": [
    {
      "company": "<screened company>",
      "classification": "<one of pass, fail, insufficient_data>",
      "leverage_status": "<one of pass, fail, unevaluable>",
      "leverage_ratio": "<two-decimal display ratio or empty>",
      "leverage_source_ids": [
        "<string>"
      ],
      "coverage_status": "<one of pass, fail, unevaluable>",
      "interest_coverage_ratio": "<two-decimal display ratio or empty>",
      "coverage_source_ids": [
        "<string>"
      ],
      "reasons": [
        "<one of leverage_exceeds_maximum, coverage_below_minimum, missing_debt, missing_ebitda, nonpositive_ebitda, missing_ebit, missing_interest_expense, nonpositive_interest_expense>"
      ]
    }
  ]
}
```

Its fields:

- `overall` (one of `pass`, `fail`, `insufficient_data`): fail, else insufficient_data, else pass
- `companies` (list): One result per requested company, in input order
  - `company` (text): Screened company
  - `classification` (one of `pass`, `fail`, `insufficient_data`): Company-level outcome
  - `leverage_status` (one of `pass`, `fail`, `unevaluable`): Leverage covenant outcome
  - `leverage_ratio` (text): Two-decimal display ratio or empty
  - `leverage_source_ids` (list): Available debt and EBITDA sources in order
  - `coverage_status` (one of `pass`, `fail`, `unevaluable`): Interest coverage covenant outcome
  - `interest_coverage_ratio` (text): Two-decimal display ratio or empty
  - `coverage_source_ids` (list): Available EBIT and interest sources in order
  - `reasons` (list): Structured failure or insufficiency reasons
