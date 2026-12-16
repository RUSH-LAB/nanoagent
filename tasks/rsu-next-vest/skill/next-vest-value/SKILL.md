---
name: next-vest-value
description: Work out which RSUs vest at someone's next vest date, from their grant notices or equity portal export, and what that vest is worth before and after sell-to-cover at a given share price.
---

# The next RSU vest and what it is worth

Someone with restricted stock units (RSUs) wants to know what their next vest brings: how many shares, how many go to taxes, and what it is worth at the share price they give you. Their grants come from their equity portal's export of their awards, from the award notices their company sent, or both. Never look the price up: use the one the person gives.

## Reading the grants

Each grant has a grant number, a grant date, a vest start date (also called the vesting commencement date), the number of units granted and a vesting schedule. The vesting is counted from the **vest start date**, never the grant date: a grant approved in the middle of a month usually starts vesting on another date.

- Only RSU awards count. Stock options (ISO, NSO) and ESPP purchases in the same export are left out, whatever they show.
- A grant whose status is cancelled or forfeited is left out. Every other status counts.
- The same grant can appear both in the export and in its award notice: a grant number counts once.

## The vesting schedule

A schedule is written as its length in years, an optional cliff, how often it vests, and optionally the share of the grant that vests each year, for example `4 years, 1 year cliff, monthly` or `4 years, 1 year cliff, semiannual, 5/15/40/40`.

- **How often**: monthly, quarterly, semiannual or annual, every 1, 3, 6 or 12 months. The vest dates fall that many months apart, counted from the vest start date: the vest at month m is on the vest start date's day of the month, m months later (on the last day of that month if it is shorter). The vest date is that date even on a weekend or a holiday.
- **The cliff** (in years or months): no vest before it. The first vest is at the cliff, and it releases everything that has accrued by then. Without a cliff the first vest is one period after the vest start date.
- **Yearly shares** like `5/15/40/40` give the percentage of the grant earned in each year of the schedule. Within a year it accrues evenly over that year's vests. Without them the grant accrues evenly over the whole schedule.

So the fraction of the grant vested by the vest at month m is m divided by the schedule's months, or, with yearly shares, the percentages of the completed years plus the current year's percentage times the months into that year over 12.

**Whole shares.** Each vest releases whole units, rounded so that the total never runs ahead: the units vested by a vest are the grant times its fraction, rounded down, and the vest releases that minus what the earlier vests released. The last vest releases whatever is left. Never divide the grant into equal pieces and round each.

## Which vest is next

The next vest date is the first vest date of any counted grant that is after today; a vest dated today has already happened. Every grant with a vest on that date vests then, and only those grants.

If the person says they are leaving the company, a vest counts only if it is on or before their last day. If no counted grant vests after today and by their last day, nothing vests.

## Taxes and value

The person tells you the share of each vest withheld for taxes (sell-to-cover). Each grant's vest is withheld separately: the units withheld from a grant are its units vesting times the rate, rounded up to a whole unit. If the person mentions no withholding, nothing is withheld.

- Units vesting: the sum over the grants vesting.
- Withheld: the sum of each grant's withheld units.
- Net: units vesting minus withheld.
- Gross value: units vesting times the price; net value: net units times the price. Round each to cents, halves up.

Compute it in code, with exact fractions for the vested fractions.

## Output format

End your reply with `<answer>` on a line of its own, then these lines, then `</answer>` on a line of its own:

```
Grant: <grant number> <units vesting>      (one line per grant vesting, grant numbers in text order)
Units vesting: <whole number>
Withheld: <whole number>
Net units: <whole number>
Gross value: <dollars, 2 decimals>
Net value: <dollars, 2 decimals>
```

Write the numbers with no `$`, no thousands separators and no spaces inside them, like `Gross value: 12345.60`. When nothing vests there are no `Grant` lines, and every other line is 0 (`Gross value: 0.00`, `Net value: 0.00`).
