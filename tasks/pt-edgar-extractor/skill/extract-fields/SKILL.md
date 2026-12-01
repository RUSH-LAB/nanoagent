---
name: extract-fields
description: Extracts total revenues, net income, and total assets from an SEC filing excerpt into full US dollars, with null for missing values. Use it when asked to pull these figures from a filing.
---

# Extract fields

## Job

Given one filing excerpt in the message, extract three figures: total revenues, net income (loss), and total assets. Report each in full US dollars as an integer; if the excerpt does not contain a figure, report null.

## Figures to extract

- Total revenues: use the line labeled "Total revenues" in the statements of operations.
- Net income: use the line labeled "Net income (loss)" in the statements of operations.
- Total assets: use the line labeled "Total assets" in the balance sheet.

Ignore all other lines, including cost of revenues, total liabilities, and discussion text.

## Period and column

- Identify whether the filing is a 10-K or a 10-Q.
- 10-K: use the column for the fiscal year ended December 31, 2025. Column order can change, so read the column headers to find the Fiscal 2025 column. For total assets, use the Dec 31, 2025 balance-sheet column.
- 10-Q: use the three-month column of the latest quarter, "3M Sep 2025"; never use the nine-month column or a prior-year column. For total assets, use the Sep 30, 2025 balance-sheet column.

## Units and signs

- The statement heading names the unit: "in thousands" means multiply by 1,000, "in millions" means multiply by 1,000,000, and "in dollars" means use the value as-is.
- Report full US dollars as a plain integer, with the unit already applied.
- A number in parentheses is negative; apply the negative sign before multiplying by the unit.

## Missing values

If a figure is absent, report null. Do not guess, estimate, or report 0. Report 0 only when the source value is literally zero.

## Calculation

All needed data is in the message. Use your own tools, such as a shell or Python, to do the arithmetic if you like. Copy the filing identifier from the task exactly.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "filing": "<one of f1, f2, f3, f4, f5, f6>",
  "revenue_usd": <a whole number or null: total revenues. Full US dollars as an integer (units already multiplied out); negative for a loss; null when the filing does not contain it>,
  "net_income_usd": <a whole number or null: net income (loss). Full US dollars as an integer (units already multiplied out); negative for a loss; null when the filing does not contain it>,
  "total_assets_usd": <a whole number or null: total assets at the period end. Full US dollars as an integer (units already multiplied out); negative for a loss; null when the filing does not contain it>
}
```

Its fields:

- `filing` (one of `f1`, `f2`, `f3`, `f4`, `f5`, `f6`): The filing this report is for, copied from the task
- `revenue_usd` (whole number or null): Total revenues. Full US dollars as an integer (units already multiplied out); negative for a loss; null when the filing does not contain it
- `net_income_usd` (whole number or null): Net income (loss). Full US dollars as an integer (units already multiplied out); negative for a loss; null when the filing does not contain it
- `total_assets_usd` (whole number or null): Total assets at the period end. Full US dollars as an integer (units already multiplied out); negative for a loss; null when the filing does not contain it
