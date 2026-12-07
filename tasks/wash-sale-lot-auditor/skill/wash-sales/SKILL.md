---
name: wash-sales
description: Work out each sale's realized gain and disallowed loss under the wash sale rule from a year of brokerage trades, share by share.
---

# Wash sales from a trade history

The person attaches their brokerage's trade history: one row per trade with `Trade Date` (MM/DD/YYYY), `Action`
(`Bought` or `Sold`), `Symbol`, `Quantity` (whole shares) and `Price` (dollars per share). No two trades share a
date. Work out every sale's realized gain or loss after wash sales, its disallowed loss, and the total.

## Rules

Track every share on its own, in cents. A bought share starts with a basis equal to its purchase price.

- Take the sales in date order and finish each before the next. A sale sells the earliest-bought shares of that
  symbol still held (first in, first out).
- A sold share whose basis is above the sale price is a loss share; its loss is basis minus price. A share sold at
  exactly its basis has no loss.
- A replacement share is an unsold share of the same symbol bought within 30 calendar days before or after the sale
  date (exactly 30 days counts, 31 does not). Shares bought after the sale count, and so do the still-unsold shares
  of the very purchase the sale took shares from. A share that has already absorbed a loss never absorbs another.
- Take the sale's loss shares in the order they were sold. Each takes the earliest-bought replacement share left;
  its whole loss is disallowed and added to that replacement share's basis, which a later sale of that share uses.
  A loss share with no replacement left keeps its loss.
- A sale's realized result is the sum over its shares of price minus basis, leaving out the disallowed losses. Its
  disallowed loss is the sum of the losses that were disallowed. The total is the sum of the realized results.
- Work it out with code, share by share.

## Output format

Explain briefly, then end your reply with `<answer>` on a line of its own, one line per sale in date order as
`<date> <symbol> <realized> <disallowed>` (the date as the file writes it, amounts in dollars with two decimals, a
loss with a leading minus, no dollar signs or thousands separators), then `Total: ` and the total realized, then
`</answer>` on a line of its own:

```
<answer>
03/02/2026 KO -120.50 45.00
05/11/2026 KO 310.00 0.00
Total: 189.50
</answer>
```
