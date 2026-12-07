---
name: normalize-startups
description: Normalize startups' messy last-round text and Y Combinator batch into US dollars at the fund's rates, a round and a season and year, with the total disclosed and the count undisclosed.
---

# Normalize startup funding and YC batches

You get companies with their last round as someone wrote it ("$5.5M Series A", "¥1.2亿 Series B", "Undisclosed seed") and their YC batch ("W24", "s2013", "Summer '21"), in a message or a tracking sheet export (columns such as `Company`, `Last round`, `YC batch`). Normalize every company in code, keeping the given order and the company names as written.

## The last round

A round text holds at most one amount with one currency, and at most one round name.

- **Currency**: `$`, `US$` or `USD` is US dollars, `€` or `EUR` euros, `£` or `GBP` pounds, `¥`, `CNY` or `RMB` yuan, before or after the number.
- **Amount**: the number (commas allowed) times its multiplier: `k` or `thousand` 1,000, `m`, `mn` or `million` 1,000,000, `b`, `bn` or `billion` 1,000,000,000, `万` 10,000 and `亿` 100,000,000.
- **Round**: pre-seed, seed or Series A to D. A text naming none is round unknown.
- **Undisclosed**: `Undisclosed`, `not disclosed`, `n/a`, `unknown` or a blank cell gives no amount, even when the text also names a round ("Undisclosed Series A" is an undisclosed Series A).

## Dollars, at the fund's rates

Convert with the fund's fixed rates, never today's market rates: US dollars per unit are USD 1, EUR 1.08, GBP 1.27 and CNY 0.14. Multiply the amount by the rate and round to whole dollars, halves away from zero.

## The batch

A batch is a season and a year. `W` or winter is Winter, `X` or spring is Spring, `S` or summer is Summer, and `F` or fall is Fall, in any letter case. A two-digit year is 2000 plus it (`W24` is Winter 2024), and a four-digit year stands as written; an apostrophe before the year is fine.

## Totals

The total is the sum of every disclosed amount in dollars ($0 when none), and the undisclosed count is how many companies give no amount.

## Output format

End your reply with the result inside `<answer>` and `</answer>`: one line per company in the given order, then the total and the undisclosed count:

```
Acme Robotics: $1,250,000, Series A, Winter 2023
Borealis Bio: undisclosed, seed, Summer 2022
Total: $1,250,000
Undisclosed: 1
```

Each company line is the company's name, its amount in whole dollars with a `$` and thousands commas (or `undisclosed`), its round (`pre-seed`, `seed`, `Series A` to `Series D`, or `round unknown`) and its batch's season and four-digit year. Nothing else goes inside the block.
