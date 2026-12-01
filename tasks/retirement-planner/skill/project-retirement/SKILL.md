---
name: project-retirement
description: Projects retirement eligibility with the fixed 4% rule using year-by-year projection. Use when asked when someone can retire given current savings, income, and expenses.
---

# Project retirement

## Job

Find the earliest whole-year age at which someone can retire under the fixed 4% rule, using only the facts supplied in the request. Do not use a saved scenario; use the values in the message. No external data is needed.

If any required personal fact is missing, ask for it before computing:
- current age
- current invested balance
- annual take-home income (net income; do not infer it from gross salary)
- current annual expenses (include all spending, in one currency)

Never invent personal facts. Optional rates not supplied are treated as absent and use the defaults below.

## Values and units

All money is integer cents in one currency; do not convert currencies. All rates are integer basis points. Rounding is to the nearest cent, with ties away from zero, applied separately to each growth amount.

Rates must be within the allowed range:
- Investment return rate and wage growth rate may be negative or positive.
- Spending inflation rate must not be negative.

A current age that is not below the fixed maximum search age is invalid; request a valid current age.

## Projection rules

Ages are whole birthdays. Start at the current age and check every birthday from the current age through the fixed maximum search age inclusive.

At each birthday, retirement qualifies if investments are at least the required amount: the inverse of the fixed withdrawal rate times that birthday's annual expenses. If the current age qualifies, retirement is immediate.

Otherwise project one working year:
1. Add the return on existing investments: round(investments × investment return rate / 10000).
2. Add that year's take-home income and subtract that year's annual expenses.
3. Use the result as the investments at the next birthday.
4. Grow income for the following year by the wage growth rate, and grow expenses for the following year by the spending inflation rate.
5. New savings do not earn returns until the following year.

If the projected investments after a working year would be negative, stop at that next birthday with reason funding_shortfall and report investments as 0. If the fixed maximum search age is reached without qualifying, reason is search_limit. If a qualifying birthday is found, reason is goal_reached and goal_reached is true; otherwise goal_reached is false and retirement_age and years_until_retirement are null. The projection age is the qualifying birthday, the birthday where the shortfall stopped the projection, or the maximum search age.

## Assumptions and defaults

Use these defaults only when the corresponding optional rate is not supplied:
- Default investment return rate.
- Default wage growth rate.
- Default spending inflation rate.

The fixed maximum search age and the fixed withdrawal rate are part of the policy. The required amount is therefore the withdrawal rate's inverse times annual expenses.

## Reporting

Report the earliest qualifying retirement age, whole years until retirement (retirement age minus current age), the final projection birthday, projected investments, projected annual expenses, the required amount, the reason, and the effective assumptions including all defaults and fixed policy. Report which optional rates used their defaults in `defaults_applied`, by their assumption field names (`investment_return_bps`, `wage_growth_bps`, `spending_inflation_bps`), in that fixed order, leaving out any rate that was supplied. The assumptions hold the effective rates, defaults filled in.

Run the projection programmatically with your own tools (for example, Python) rather than hand-calculating the year-by-year results.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value.

```json
{
  "goal_reached": "<true or false, not text: boolean>",
  "retirement_age": "<a whole number, not text: earliest whole-year retirement age, or null if not found, or null>",
  "years_until_retirement": "<a whole number, not text: whole years until retirement, or null if not found, or null>",
  "projection_age": "<a whole number, not text: age at the final target check or unfunded year end>",
  "projected_investments_cents": "<a whole number, not text: investments at projection_age; zero if an income shortfall exhausted funds>",
  "projected_annual_expenses_cents": "<a whole number, not text: annual expenses projected for projection_age>",
  "required_investments_cents": "<a whole number, not text: 25 times projected annual expenses>",
  "reason": "<string>",
  "assumptions": {
    "current_age": "<a whole number, not text: integer>",
    "investments_cents": "<a whole number, not text: current invested balance in integer cents; ask if missing. No currency conversion is performed>",
    "annual_income_cents": "<a whole number, not text: annual take-home income in integer cents; ask if missing. Do not infer taxes from gross salary>",
    "annual_expenses_cents": "<a whole number, not text: current annual expenses in integer cents; ask if missing. Include all spending; use one currency>",
    "investment_return_bps": "<a whole number, not text: integer>",
    "wage_growth_bps": "<a whole number, not text: integer>",
    "spending_inflation_bps": "<a whole number, not text: integer>",
    "max_search_age": "<a whole number, not text: integer>",
    "withdrawal_rate_bps": "<a whole number, not text: integer>"
  },
  "defaults_applied": [
    "<string>"
  ]
}
```

Its fields:

- `goal_reached` (true or false)
- `retirement_age` (whole number or null): Earliest whole-year retirement age, or null if not found
- `years_until_retirement` (whole number or null): Whole years until retirement, or null if not found
- `projection_age` (whole number): Age at the final target check or unfunded year end
- `projected_investments_cents` (whole number): Investments at projection_age; zero if an income shortfall exhausted funds
- `projected_annual_expenses_cents` (whole number): Annual expenses projected for projection_age
- `required_investments_cents` (whole number): 25 times projected annual expenses
- `reason` (text)
- `assumptions` (object): All effective inputs, including defaults and fixed policy
  - `current_age` (whole number)
  - `investments_cents` (whole number): Current invested balance in integer cents; ask if missing. No currency conversion is performed
  - `annual_income_cents` (whole number): Annual take-home income in integer cents; ask if missing. Do not infer taxes from gross salary
  - `annual_expenses_cents` (whole number): Current annual expenses in integer cents; ask if missing. Include all spending; use one currency
  - `investment_return_bps` (whole number)
  - `wage_growth_bps` (whole number)
  - `spending_inflation_bps` (whole number)
  - `max_search_age` (whole number)
  - `withdrawal_rate_bps` (whole number)
- `defaults_applied` (list): Names of nullable input fields that used their defaults
