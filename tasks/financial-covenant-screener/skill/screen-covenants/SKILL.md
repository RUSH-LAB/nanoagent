---
name: screen-covenants
description: Test borrowers' figures for a fiscal year against a total leverage maximum and an interest coverage minimum, from the lender's spreading-tool export or figures given in a message.
---

# Screen financial covenants

## The figures

The spreading tool's export is a CSV with one row per figure: `Borrower`, `Period` (such as `FY2024`), `Line Item` (`Total Debt`, `EBITDA`, `EBIT` or `Interest Expense`), `Amount` and `Units` (`USD thousands` or `USD millions`). A borrower's figures can be spread in different units (a balance sheet in millions, an income statement in thousands), so convert every amount to dollars before dividing.

Use only the figures for the fiscal year being tested. An export can hold other years too; a figure missing for the tested year stays missing, even when another year has it.

Screen every borrower with figures for the tested year, unless the person names which ones.

## The covenants

- Total leverage = Total Debt / EBITDA. It passes when it is at most the maximum.
- Interest coverage = EBIT / Interest Expense. It passes when it is at least the minimum.

A ratio exactly on its limit passes. Compare the exact ratio with the limit, never the rounded one: a leverage of 3.5004x is over a 3.50x maximum even though it shows as 3.50.

A covenant cannot be tested when one of its two figures is missing, or when its denominator (EBITDA, or Interest Expense) is zero or negative. A negative numerator is a real ratio and is tested like any other: a negative EBIT over a positive interest expense is a negative coverage, and it fails.

## A borrower's result

- `fail` if either covenant is tested and fails, even when the other cannot be tested;
- otherwise `insufficient data` if either covenant cannot be tested;
- otherwise `pass`.

The overall result is `fail` if any borrower fails, otherwise `insufficient data` if any borrower has insufficient data, otherwise `pass`.

## Output format

End your reply with `<answer>`, then the answer lines, then `</answer>`, each on a line of its own. Write one line per borrower screened, then one overall line:

- `<Borrower>: <result>, leverage <ratio>, interest coverage <ratio>`, with the borrower's name exactly as given, the result `pass`, `fail` or `insufficient data`, and each ratio with two decimals, rounded half up (2.345 shows as 2.35), or `n/a` when that covenant cannot be tested;
- `Overall: <result>`.

For example:

```
<answer>
Alder Freight Co: pass, leverage 2.10, interest coverage 5.25
Birch Retail LLC: insufficient data, leverage 1.80, interest coverage n/a
Overall: insufficient data
</answer>
```
