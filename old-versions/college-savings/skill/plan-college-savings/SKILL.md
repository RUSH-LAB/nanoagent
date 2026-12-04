---
name: plan-college-savings
description: Calculates the minimum monthly college savings contribution from custom inputs, with defaults for return and inflation. Use it when asked how much to save for college.
---

# Plan college savings

## Job

Find the smallest fixed monthly contribution, in whole cents, that lets current savings plus monthly deposits pay every forecast annual college bill. Work from the values in the request. Do not fetch or invent data.

Ask for any missing item among: months until enrollment, current savings, the annual all-in college cost in today's money, and the number of college years. Never make up these facts.

If an investment return, college-cost inflation rate, or monthly budget is not supplied, treat it as unspecified. Unspecified rates get the defaults below. An unspecified budget means there is no budget limit.

## Defaults and units

- Use one currency for all amounts.
- All monetary amounts are integer cents.
- Rates are integer basis points; 100 basis points = 1%.
- Default nominal investment return: 500 basis points.
- Default college-cost inflation: 400 basis points.
- Monthly investment return is the annual rate divided by 12.

## Rounding

- Round monthly investment growth to the nearest cent, with ties away from zero.
- Round each inflation-adjusted college cost to whole cents; use the same nearest-cent convention.
- Do not discount future costs to a present value.

## Timing and deposits

- If enrollment is M months away, the first annual bill is due at month M.
- Annual bills repeat every 12 months after that, for the number of college years.
- A bill due at month 0 is due immediately, before any monthly processing.
- Deposits happen at month-end. If M is greater than 0, deposits occur in months 1 through M inclusive, and no deposits occur after the deposit immediately before the first bill.
- If M is 0, no monthly deposit occurs before the first bill.
- College costs inflate only at 12-month anniversaries from today: months 12, 24, 36, and so on.
- At each inflation anniversary, update the current annual college cost by the inflation rate, round, and use the updated cost for later bills.

## Monthly projection

Start with current savings as the opening balance. For each month from 1 through the final bill month, process in this order:

1. Add investment growth to the opening balance, rounded.
2. If the month is a deposit month, add the monthly contribution.
3. If the month is an inflation anniversary, update the annual college cost.
4. If the month is a bill month, subtract the current annual college cost.

A plan fails if the balance is negative immediately after paying any bill. Later growth cannot repair that failure. A balance of exactly zero after a bill is acceptable.

Stop immediately after the final annual bill. Do not project beyond it.

When reporting the balance just before the first bill, include the final deposit and interest from that month, but do not subtract the first bill yet.

## Finding the minimum contribution

Search for the smallest whole-cent monthly contribution that pays every bill. Zero is a valid contribution if it works.

The optional monthly budget does not cap this search. Find the true minimum first, then check it against the budget.

Use your own calculation tools, such as a shell or Python script, for the month-by-month simulation and search. Do not hand-project or hand-search.

Use binary search: find a working upper bound, then narrow to the smallest amount that succeeds. Verify the result by simulating the found amount and also simulating one cent less.

## Immediate enrollment

When enrollment is immediate, no monthly contribution can be made before the first bill.

If current savings alone can pay every annual bill, the minimum monthly contribution is zero and no additional savings are needed.

If current savings alone cannot pay every bill, no fixed monthly plan is possible. Determine the smallest extra amount to add to current savings today that lets the no-deposit projection pay all bills. The first shortfall is the first bill month where that no-deposit projection goes negative; month 0 means the immediate bill cannot be paid.

## Budget handling

- If no budget was supplied, report no budget-fit information at all.
- If a budget was supplied and a monthly plan is possible, the plan fits when the minimum contribution is no more than the budget. Otherwise it does not fit, and the shortfall is the minimum contribution minus the budget.
- If no monthly plan is possible, the plan does not fit the budget, and no shortfall is applicable.

## Reported assumptions

Report every effective value used: months until enrollment, current savings, annual college cost in today's money, number of college years, investment return in basis points, college-cost inflation in basis points, and the optional monthly budget.

If a rate was not supplied and a default was used, show the defaulted value and say that the default was applied. An unspecified budget stays null and is not a defaulted rate.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "monthly_plan_possible": <true or false: whether a fixed monthly contribution can fund all annual bills; true also when zero contributions suffice>,
  "reason": "<funded or upfront_funding_gap. Affordability is reported separately>",
  "minimum_monthly_contribution_cents": <a whole number or null: smallest contribution in whole cents; null when enrollment today leaves an upfront funding gap>,
  "projected_savings_at_enrollment_cents": <a whole number: account balance immediately before the first annual bill, including the final pre-enrollment deposit>,
  "projected_total_college_cost_cents": <a whole number: sum of every inflation-adjusted annual college bill, not a present value>,
  "projected_balance_after_final_payment_cents": <a whole number or null: remaining savings immediately after the final annual bill; null if the current situation cannot fund all bills>,
  "additional_savings_needed_now_cents": <a whole number: minimum extra savings needed today when enrollment is immediate and unfunded; zero otherwise under the proposed monthly plan>,
  "first_shortfall_month": <a whole number or null: first unfunded bill month, measured from today (0 means now); null for a funded monthly plan>,
  "fits_monthly_budget": <true or false or null: whether the minimum plan fits the supplied budget; null if no budget was given, false for an upfront funding gap>,
  "monthly_budget_shortfall_cents": <a whole number or null: amount the monthly minimum exceeds the budget; null without a budget or without a possible monthly plan>,
  "assumptions": {
    "months_until_enrollment": <a whole number: whole months until enrollment (0 to 360); ask if missing. N months means N month-end deposits before the first bill>,
    "current_savings_cents": <a whole number: current college savings in integer cents; ask if missing. Use one currency>,
    "annual_college_cost_cents": <a whole number: annual all-in college cost in today's money, integer cents; ask if missing. Include tuition/housing as desired>,
    "college_years": <a whole number: number of annual college bills (1 to 10); ask if missing>,
    "investment_return_bps": <a whole number: nominal annual investment return in basis points; null defaults to 500 (5%). Monthly return = annual rate / 12>,
    "cost_inflation_bps": <a whole number: annual college-cost inflation in basis points; null defaults to 400 (4%). Applied at 12-month anniversaries from today>,
    "monthly_budget_cents": <a whole number or null: optional affordable monthly contribution in cents; null means no budget supplied, not a cap on the required amount>
  },
  "defaults_applied": [
    "<string>"
  ]
}
```

Its fields:

- `monthly_plan_possible` (true or false): Whether a fixed monthly contribution can fund all annual bills; true also when zero contributions suffice
- `reason` (text): funded or upfront_funding_gap. Affordability is reported separately
- `minimum_monthly_contribution_cents` (whole number): Smallest contribution in whole cents; null when enrollment today leaves an upfront funding gap
- `projected_savings_at_enrollment_cents` (whole number): Account balance immediately before the first annual bill, including the final pre-enrollment deposit
- `projected_total_college_cost_cents` (whole number): Sum of every inflation-adjusted annual college bill, not a present value
- `projected_balance_after_final_payment_cents` (whole number): Remaining savings immediately after the final annual bill; null if the current situation cannot fund all bills
- `additional_savings_needed_now_cents` (whole number): Minimum extra savings needed today when enrollment is immediate and unfunded; zero otherwise under the proposed monthly plan
- `first_shortfall_month` (whole number): First unfunded bill month, measured from today (0 means now); null for a funded monthly plan
- `fits_monthly_budget` (true or false): Whether the minimum plan fits the supplied budget; null if no budget was given, false for an upfront funding gap
- `monthly_budget_shortfall_cents` (whole number): Amount the monthly minimum exceeds the budget; null without a budget or without a possible monthly plan
- `assumptions` (object): All effective input values, including default rates and the optional budget
  - `months_until_enrollment` (whole number): Whole months until enrollment (0 to 360); ask if missing. N months means N month-end deposits before the first bill
  - `current_savings_cents` (whole number): Current college savings in integer cents; ask if missing. Use one currency
  - `annual_college_cost_cents` (whole number): Annual all-in college cost in today's money, integer cents; ask if missing. Include tuition/housing as desired
  - `college_years` (whole number): Number of annual college bills (1 to 10); ask if missing
  - `investment_return_bps` (whole number): Nominal annual investment return in basis points; null defaults to 500 (5%). Monthly return = annual rate / 12
  - `cost_inflation_bps` (whole number): Annual college-cost inflation in basis points; null defaults to 400 (4%). Applied at 12-month anniversaries from today
  - `monthly_budget_cents` (whole number): Optional affordable monthly contribution in cents; null means no budget supplied, not a cap on the required amount
- `defaults_applied` (list): Nullable rate fields that used defaults. Missing budget stays null; it is not a defaulted rate

If the task cannot be done for the case you are given (for example, the day or window has not ended, the market was closed, or no data covers it), write `{"refused": "<why>"}` to `answer.json` instead.
