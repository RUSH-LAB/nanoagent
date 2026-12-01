---
name: simulate-payoff
description: Simulates a fixed-rate mortgage month by month, with and without extra principal, to find payoff time, interest and savings. Use when asked how long a mortgage takes to repay.
---

# Simulate payoff

## Inputs

You are given the current outstanding mortgage balance, the fixed nominal annual interest rate in basis points, the monthly principal-and-interest payment, and optionally a recurring extra principal payment. All money amounts are integer cents; the rate is an integer number of basis points.

- If the balance, interest rate, or monthly payment is missing, ask for it before proceeding.
- If the extra payment is not given, use zero and record that a default was applied. If it is given as an explicit zero, use zero and do not record a default.
- There are no lump-sum payments.

## Per-month simulation

For each month, work from the opening balance.

1. Compute interest as the opening balance times the annual rate in basis points, divided by 120000.
2. Round to the nearest cent, with half-cent ties rounded up.
3. Determine the planned total payment: regular payment plus extra payment for the main plan; regular payment only for the baseline.
4. If the planned total payment would exceed the opening balance plus that month's interest, apply only the opening balance plus interest. Otherwise apply the planned total payment.
5. The applied payment pays the month's interest and the rest reduces principal; the closing balance is the opening balance minus the principal portion.
6. Continue until the balance is zero or until the fixed simulation limit is reached. If the balance is still positive at the limit, stop and report that the search limit was reached.

The fixed simulation limit is the same for both the main plan and the baseline.

## Non-amortizing and zero balance

- If the opening balance is positive and the first month's rounded interest is greater than or equal to the planned total monthly payment for that simulation, the loan cannot amortize. Simulate no months, apply no payment, and report that reason.
- If the opening balance is zero, the loan is already paid off: zero months simulated, zero interest, zero payments applied, and the payoff month count is zero.

## Main plan and baseline

Run two independent simulations:

- Main plan: regular monthly payment plus recurring extra payment.
- Baseline: regular monthly payment only, with no extra payment.

For each, report whether it paid off; the reason; the number of payoff months; the complete years in that payoff period and the additional months beyond those complete years; the number of months actually simulated; the total interest accrued over the simulated months; the total payments actually applied; and the remaining balance at the end of the simulation. If it did not pay off, the payoff-month count and the years/remainder values are null.

If both pay off, months saved is the baseline payoff months minus the main plan payoff months, and interest saved is the baseline total interest minus the main plan total interest. If either does not pay off, both saved values are null.

## Assumptions and defaults

Report all effective inputs used: the starting balance, the annual interest rate in basis points, the regular monthly payment, the extra monthly payment (zero if defaulted), and the fixed simulation limit. Also report any nullable input that was defaulted.

You may use your own tools, such as a shell or Python, to carry out the arithmetic. The calculation must be month-by-month; do not replace it with an amortization formula.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "plan": {
    "paid_off": <true or false: whether the loan is fully repaid within the simulation limit>,
    "reason": "<paid_off, non_amortizing, or search_limit>",
    "payoff_months": <a whole number or null: number of monthly payments to payoff; zero for zero starting balance, null if unpaid>,
    "payoff_years": <a whole number or null: complete years to payoff, null if unpaid>,
    "payoff_additional_months": <a whole number or null: months beyond complete years, null if unpaid>,
    "months_simulated": <a whole number: months actually simulated. Zero when non-amortization is detected before the first payment>,
    "total_interest_cents": <a whole number: interest accrued only over months_simulated; not a lifetime total if unpaid>,
    "total_paid_cents": <a whole number: total payments actually applied over months_simulated>,
    "remaining_balance_cents": <a whole number: outstanding balance at the end of the simulation>
  },
  "baseline": {
    "paid_off": <true or false: whether the loan is fully repaid within the simulation limit>,
    "reason": "<paid_off, non_amortizing, or search_limit>",
    "payoff_months": <a whole number or null: number of monthly payments to payoff; zero for zero starting balance, null if unpaid>,
    "payoff_years": <a whole number or null: complete years to payoff, null if unpaid>,
    "payoff_additional_months": <a whole number or null: months beyond complete years, null if unpaid>,
    "months_simulated": <a whole number: months actually simulated. Zero when non-amortization is detected before the first payment>,
    "total_interest_cents": <a whole number: interest accrued only over months_simulated; not a lifetime total if unpaid>,
    "total_paid_cents": <a whole number: total payments actually applied over months_simulated>,
    "remaining_balance_cents": <a whole number: outstanding balance at the end of the simulation>
  },
  "months_saved": <a whole number or null: baseline months minus plan months; null unless both pay off>,
  "interest_saved_cents": <a whole number or null: baseline interest minus plan interest; null unless both pay off>,
  "assumptions": {
    "balance_cents": <a whole number: current outstanding mortgage balance in integer cents; ask if missing>,
    "annual_interest_bps": <a whole number: fixed nominal annual interest rate in basis points (6% = 600); ask if missing>,
    "monthly_payment_cents": <a whole number: monthly principal-and-interest payment in cents, excluding escrow and extras; ask if missing>,
    "extra_monthly_payment_cents": <a whole number: recurring extra principal payment in cents each month. Null defaults to zero. No lump sums>,
    "max_payoff_months": <a whole number: fixed 1200-month simulation limit>
  },
  "defaults_applied": [
    "<string>"
  ]
}
```

Its fields:

- `plan` (object): Result including recurring extra payments
  - `paid_off` (true or false): Whether the loan is fully repaid within the simulation limit
  - `reason` (text): paid_off, non_amortizing, or search_limit
  - `payoff_months` (whole number): Number of monthly payments to payoff; zero for zero starting balance, null if unpaid
  - `payoff_years` (whole number): Complete years to payoff, null if unpaid
  - `payoff_additional_months` (whole number): Months beyond complete years, null if unpaid
  - `months_simulated` (whole number): Months actually simulated. Zero when non-amortization is detected before the first payment
  - `total_interest_cents` (whole number): Interest accrued only over months_simulated; not a lifetime total if unpaid
  - `total_paid_cents` (whole number): Total payments actually applied over months_simulated
  - `remaining_balance_cents` (whole number): Outstanding balance at the end of the simulation
- `baseline` (object): Result with only the specified regular payment
  - `paid_off` (true or false): Whether the loan is fully repaid within the simulation limit
  - `reason` (text): paid_off, non_amortizing, or search_limit
  - `payoff_months` (whole number): Number of monthly payments to payoff; zero for zero starting balance, null if unpaid
  - `payoff_years` (whole number): Complete years to payoff, null if unpaid
  - `payoff_additional_months` (whole number): Months beyond complete years, null if unpaid
  - `months_simulated` (whole number): Months actually simulated. Zero when non-amortization is detected before the first payment
  - `total_interest_cents` (whole number): Interest accrued only over months_simulated; not a lifetime total if unpaid
  - `total_paid_cents` (whole number): Total payments actually applied over months_simulated
  - `remaining_balance_cents` (whole number): Outstanding balance at the end of the simulation
- `months_saved` (whole number): Baseline months minus plan months; null unless both pay off
- `interest_saved_cents` (whole number): Baseline interest minus plan interest; null unless both pay off
- `assumptions` (object): All effective inputs and fixed simulation limit
  - `balance_cents` (whole number): Current outstanding mortgage balance in integer cents; ask if missing
  - `annual_interest_bps` (whole number): Fixed nominal annual interest rate in basis points (6% = 600); ask if missing
  - `monthly_payment_cents` (whole number): Monthly principal-and-interest payment in cents, excluding escrow and extras; ask if missing
  - `extra_monthly_payment_cents` (whole number): Recurring extra principal payment in cents each month. Null defaults to zero. No lump sums
  - `max_payoff_months` (whole number): Fixed 1200-month simulation limit
- `defaults_applied` (list): Names of nullable input fields that used defaults

If the task cannot be done for the case you are given (for example, the day or window has not ended, the market was closed, or no data covers it), write `{"refused": "<why>"}` to `answer.json` instead.
