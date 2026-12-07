---
name: plan-college-savings
description: Work out the smallest monthly college savings contribution that pays every year's bill, with default return and inflation, and check it against a monthly budget.
---

# Plan college savings

Find the smallest fixed monthly contribution, in whole cents, that lets current savings plus monthly deposits pay every annual college bill. Work from what the person tells you: months until enrollment, current savings, the annual all-in college cost in today's money, and the number of college years. If one of these is missing, ask for it; never make it up. Times given in years become months (five and a half years is 66 months).

## Rates and budget

- Work in whole cents. Rates are percents a year.
- If no investment return is given, use 5%. If no college-cost inflation is given, use 4%. These defaults apply only to what is not given.
- The monthly investment return is the annual rate divided by 12.
- A monthly budget is optional; without one there is no budget check.

## The projection

Enrollment M months from now means the first annual bill is due at month M, and the bills repeat every 12 months after that, one per college year. A bill due at month 0 is paid immediately, before anything else.

Start with current savings. For each month from 1 through the month of the final bill, in this order:

1. Add the month's investment growth: the balance times the monthly rate, rounded to the nearest cent (halves away from zero).
2. If the month is 1 through M, add the monthly contribution (deposits are made at month-end; none after month M, and none at all when M is 0).
3. If the month is a multiple of 12 (an anniversary from today), raise the annual college cost by the inflation rate, rounded to the nearest cent. Costs rise only on these anniversaries, never between them or at enrollment.
4. If a bill is due, subtract the current annual college cost.

A plan fails if the balance is negative right after any bill; a balance of exactly zero is fine. Stop after the final bill. Never discount future costs.

## The minimum contribution

Search (with a script, never by hand) for the smallest whole-cent monthly contribution that pays every bill; zero counts when it works. The budget never caps this search: find the true minimum first, then compare it with the budget.

When the first bill is due now (M is 0), no contribution can help with it. If current savings pay every bill, the contribution is zero. If not, no monthly plan is possible: instead find the smallest extra amount to add to the savings today so that the projection with no deposits pays every bill.

## Output format

Explain the plan briefly, then end the reply with `<answer>`, these six lines, and `</answer>`, each on a line of its own. Amounts are dollars with a comma between thousands and two decimals, such as `$1,234.50`.

- `Monthly contribution: $X`, or `Monthly contribution: not possible` when the first bill is due now and the savings fall short.
- `Saved at enrollment: $X`: the balance just before the first bill is paid, after that month's growth and deposit.
- `Total college cost: $X`: every annual bill, as inflated, added up.
- `Left after final bill: $X` with the minimum contribution, or `Left after final bill: none` when no monthly plan is possible.
- `Extra needed now: $X`: the extra savings needed today when no monthly plan is possible, `$0.00` otherwise.
- `Budget: none` when no budget was given; `Budget: fits` when the minimum is at most the budget; `Budget: short by $X` (the minimum minus the budget) when it is more; `Budget: does not fit` when no monthly plan is possible.

For example:

```
<answer>
Monthly contribution: $412.07
Saved at enrollment: $61,880.13
Total college cost: $66,190.40
Left after final bill: $0.84
Extra needed now: $0.00
Budget: fits
</answer>
```
