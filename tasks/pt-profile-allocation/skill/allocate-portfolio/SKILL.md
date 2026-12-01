---
name: allocate-portfolio
description: Allocates a scored stock universe to weights that obey position, sector and cash limits while maximizing total score. Use when asked to pick portfolio weights.
---

# Allocate portfolio

## Goal

Choose a weight for each stock in the supplied universe. A weight is a share of the whole portfolio. Cash is the whole portfolio minus the sum of all stock weights. Maximize the total score, which is the sum over held stocks of weight times score.

## Limits

- Each stock weight is between zero and the position cap. No short positions.
- The weights of all stocks in the same sector add up to at most the sector cap.
- Cash must be at least the cash floor, so the total invested weight is at most the whole portfolio minus the cash floor.
- Use only the stock identifiers given in the universe.
- Never hold a stock whose score is zero or below.

## Allocation method

1. Start with no stock holdings and a remaining budget equal to the whole portfolio minus the cash floor.
2. Sort the stocks by score, highest first. If scores tie, any order gives the same maximum total score; use the listed order as the convention.
3. For each stock in that order, while its score is positive and budget remains, give it the largest weight that still obeys the position cap, the sector's remaining room, and the remaining budget.
4. Stop when the budget is fully used or the next stock has a score of zero or below.
5. Leave any unused budget as cash. Cash may be larger than the cash floor if the caps stop the allocation early.

This greedy fill is optimal because all the limits are upper bounds. Any feasible allocation that reaches the same maximum total score is acceptable.

## Invalid cases

A case is invalid if any limit cannot be met:

- The cash floor is below zero or above the whole portfolio.
- The position cap or sector cap is zero or below, or above the whole portfolio.
- The same stock identifier appears more than once in the universe.

For an invalid case, no stock is held and the cash portion is null. Otherwise the case is valid.

## Special case

If no stock has a positive score, no stock is held and the cash portion is the whole portfolio. This case is still valid.

## Conventions

- Weights are decimal shares of the portfolio; do not round intermediate or final weights.
- A stock with zero weight is not held and is not included in the allocation.
- Copy the case identifier exactly as supplied.
- Compute from the case data in the request; using a shell or Python is fine.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "case": "<one of conservative, moderate, aggressive, all-negative, bad-limits>",
  "status": "<one of ok, invalid-input>",
  "weights": {
    "<key>": "<a number, not text: number>"
  },
  "cash": <a number or null: the cash weight>
}
```

Its fields:

- `case` (one of `conservative`, `moderate`, `aggressive`, `all-negative`, `bad-limits`): The case this report is for, copied from the task
- `status` (one of `ok`, `invalid-input`): ok, or invalid-input when the limits cannot be met (a limit outside its range, a duplicate ticker)
- `weights` (object): Ticker to weight; leave out tickers with weight 0; {} when invalid-input or all cash
  - each key maps to a number
- `cash` (number or null): The cash weight
