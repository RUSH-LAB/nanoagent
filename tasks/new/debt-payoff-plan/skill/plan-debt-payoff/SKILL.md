---
name: plan-debt-payoff
description: Plan paying off several debts with one fixed monthly amount, avalanche or snowball, and report when each is paid off and the total interest.
---

# Plan a debt payoff

Someone has several debts (credit cards, a car loan, student loans) and a fixed amount they can put toward all of them each month. Work out, month by month, when each debt is paid off and how much interest they pay in all.

You need each debt's name, current balance, APR and minimum monthly payment, usually from the list the person keeps, and the total they can pay each month. If the monthly amount is missing, ask for it; never make it up. Leave out any debt with a zero balance and any totals row their list may have. Use each debt's name exactly as their list writes it.

Work in whole cents and simulate in code, not by hand.

## Which debt gets the extra money

Rank the debts once, at the start, and keep that order to the end.

- **Avalanche** (the default): highest APR first; between equal APRs, the smaller balance first; if still equal, the order of their list.
- **Snowball**, only when the person asks to clear the smallest balances first: smallest balance first; between equal balances, the higher APR first; if still equal, the order of their list.

## Each month

Starting with month 1, for every debt not yet paid off:

1. **Interest.** Add the month's interest: balance × APR ÷ 12, rounded to the nearest cent, halves rounded up.
2. **Minimums.** Pay each debt its minimum payment, or its whole balance if that is less.
3. **The rest.** Whatever is left of the monthly amount goes to the debts in rank order: the first unpaid debt takes as much as it needs to reach zero, then the next one, until the money runs out. Money left over once every debt is paid is not carried anywhere.

A debt is paid off in the month its balance reaches zero. When one is paid off, the money that went to it simply flows to the next debt in rank order from the following month on.

The plan is **not possible** when the monthly amount is less than the sum of every debt's minimum payment. It **never** finishes when a debt is still unpaid after 600 months.

## Output format

Explain the plan briefly, then end the reply with `<answer>`, the lines below, and `</answer>`, each on a line of its own. Money is dollars with a comma between thousands and two decimals, such as `$1,234.50`.

- `Months to debt-free: N`, the month the last debt is paid off, or `Months to debt-free: not possible`, or `Months to debt-free: never`.
- `Total interest: $X`, all the interest added over the plan, or `Total interest: n/a` when the plan is not possible or never finishes.
- Then, only when the plan finishes, one line per debt in the order they are paid off, `<name>: month N`; debts paid off in the same month follow rank order.

For example:

```
<answer>
Months to debt-free: 31
Total interest: $3,418.27
Store card: month 4
Visa: month 17
Car loan: month 31
</answer>
```
