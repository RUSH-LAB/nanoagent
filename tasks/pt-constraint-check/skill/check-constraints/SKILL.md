---
name: check-constraints
description: Checks a proposed portfolio allocation against investor limits and lists every broken rule with its subject. Use when asked whether an allocation is compliant.
---

# Check constraints

## Task

You are given a proposed allocation with holding weights, each holding identified by its ticker, along with cash, sector totals, the total weight, and the applicable limits: maximum weight per holding, maximum weight per sector, minimum cash, allowed tickers, and a total-weight tolerance. Determine whether the allocation complies and identify every rule that is broken.

## Rules

There are six possible violations.

- **Max position**: a holding's weight is greater than the maximum allowed for a holding. Subject: that holding's ticker.
- **Max sector**: a sector's total weight is greater than the maximum allowed for a sector. Subject: the sector name.
- **Min cash**: the cash weight is less than the minimum allowed cash. Subject: `CASH`.
- **Disallowed ticker**: a holding's ticker is not in the allowed-ticker list. Subject: that holding's ticker.
- **Negative weight**: a holding's weight is less than zero. Subject: that holding's ticker.
- **Weights sum**: the total weight differs from `1` by more than `0.000001`. Subject: `PORTFOLIO`.

## Limits and comparisons

- Compare all numbers exactly as they are given. Do not recompute or round sector totals or the total weight.
- A value exactly equal to a limit is not a violation. If a limit says “at most X”, a value of X is allowed; if a limit says “at least X”, a value of X is allowed.
- The total weight is within tolerance only if its difference from `1` is no more than `0.000001`.

## Working through the allocation

1. For every holding, check its weight against the maximum holding weight, whether its ticker is allowed, and whether its weight is negative. These checks are independent: one holding can break several rules, and each broken rule is reported separately.
2. For every sector, check its total weight against the maximum sector weight.
3. Compare the cash weight to the minimum cash limit.
4. Compare the total weight to `1` with the given tolerance.

## Reporting violations

- Report each broken rule with its subject. Do not list the same rule and subject twice.
- A holding that breaks multiple rules yields one violation per broken rule.
- The allocation is compliant only when there are no violations. If any rule is broken, the allocation is not compliant.
- When nothing is broken, report that there are no violations.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "case": "<one of main, at-limits, sum-error, all-cash>",
  "compliant": <true or false: true only when there is no violation>,
  "violations": [
    {
      "rule": "<one of max-position, max-sector, min-cash, disallowed-ticker, negative-weight, weights-sum>",
      "subject": "<string>"
    }
  ]
}
```

Its fields:

- `case` (one of `main`, `at-limits`, `sum-error`, `all-cash`): The case this report is for, copied from the task
- `compliant` (true or false): True only when there is no violation
- `violations` (list): Every broken rule, one entry per rule and subject; [] for none
  - `rule` (one of `max-position`, `max-sector`, `min-cash`, `disallowed-ticker`, `negative-weight`, `weights-sum`): The rule that is broken
  - `subject` (text)

List `violations` sorted by `rule`, then by `subject`, A to Z (plain character order, as Python's sorted() gives).
