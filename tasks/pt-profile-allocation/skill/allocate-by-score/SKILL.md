---
name: allocate-by-score
description: Turn a scored stock screen into portfolio weights with the highest total score that a risk profile's position cap, sector cap and cash floor allow.
---

# Allocate a portfolio from a scored screen

The screen, `screen.csv`, lists the stocks the model scored: `Ticker`, `Company`, `Sector` and `Score`. The risk profile gives three limits, as percentages of the whole portfolio: a **position cap** (no stock above it), a **sector cap** (the stocks of one sector together at most it) and a **cash floor** (at least that much stays in cash). Cash is whatever is not invested.

## The goal

Choose a weight for each stock to make the **total score** as high as possible: the sum, over the stocks held, of weight times score. Only the stocks on the screen may be held, never short (no weight below 0).

## How to find it

Every limit is a cap, so filling the best scores first gives the highest total:

1. The budget is 100% minus the cash floor.
2. Go through the stocks from the highest score down. Give each the largest weight that stays within the position cap, what is left of its sector's cap, and what is left of the budget. A stock whose sector is already full gets nothing, but keep going: the next stock may be in another sector.
3. Stop when the budget is used up or the next score is 0 or below. A stock with a score of 0 or below is never held: it can only lower the total.
4. What is not invested is cash. It may be more than the floor when the caps stop the fill early, or when too few stocks score above 0.

Stocks with equal scores can be filled in any order: every such allocation reaches the same total.

## Output format

Explain briefly how the limits shaped the result, then end your reply with `<answer>` on a line of its own, then one line per stock held, as its ticker, `: ` and its weight as a percentage (`AAPL: 12.5%`), in any order, then `Cash: ` and the cash percentage, then `</answer>` on a line of its own. Leave out stocks with no weight. The weights and cash add up to 100%:

```
<answer>
ACME: 15%
BOLT: 15%
CRUX: 7.5%
Cash: 62.5%
</answer>
```
