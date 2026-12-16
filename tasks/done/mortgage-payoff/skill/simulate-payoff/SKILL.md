---
name: simulate-payoff
description: Simulate paying off a fixed-rate mortgage month by month, with and without a recurring extra principal payment, and report payoff months, total interest and the savings.
---

# Mortgage payoff

You need the current balance, the fixed annual interest rate and the regular monthly principal-and-interest payment (leave escrow, taxes and insurance out). An extra monthly principal payment is optional; none means zero. If the balance, the rate or the payment is missing, ask for it.

Work in whole cents and simulate in code, not by hand.

## One schedule

Each month, starting from the balance:

1. Interest for the month = balance × annual rate ÷ 12, rounded to the nearest cent, halves rounded away from zero.
2. The payment applied is the monthly payment, but never more than balance + that month's interest (the last payment is smaller).
3. New balance = balance + interest − payment applied.
4. Stop when the balance reaches zero; the number of months is the payoff time. Total interest is the sum of the monthly interest.

A schedule **never pays off** when:

- the payment is not more than the first month's interest (the loan never shrinks), or
- the balance is still above zero after 1200 months.

A balance of zero is paid off in 0 months.

## Two schedules

- **Plan**: the regular payment plus the extra payment every month.
- **Baseline**: the regular payment alone.

Months saved = baseline months − plan months, and interest saved = baseline interest − plan interest, only when both pay off.

## Output format

Explain briefly, then end the reply with the answer between `<answer>` and `</answer>`, each on a line of its own, holding exactly these six lines (money in dollars with thousands separators and two decimals, such as `$1,234.56`):

```
<answer>
Plan months: <months, or never>
Plan interest: <total interest, or never>
Baseline months: <months, or never>
Baseline interest: <total interest, or never>
Months saved: <months, or n/a>
Interest saved: <amount, or n/a>
</answer>
```
