---
name: derive-signals
description: Compute a stock's short and long simple moving averages, its simple RSI and the crossover signal as of a date, from daily closes or a price history export.
---

# Moving averages, RSI and the signal as of a date

You get daily closing prices, usually a price history export, sometimes a few closes in a message, plus the date to compute as of, the two moving-average windows and the RSI period. Compute in code.

## The prices

- A Yahoo Finance download has `Date` (YYYY-MM-DD), `Open`, `High`, `Low`, `Close`, `Adj Close` and `Volume`. Use **Adj Close**: Yahoo adjusts both `Close` and `Adj Close` for splits, so a split needs no further adjustment, but only `Adj Close` accounts for dividends.
- A nasdaq.com export has `Date` (MM/DD/YYYY), `Close/Last` (with a `$`), `Volume`, `Open`, `High`, `Low`, newest first. Use `Close/Last`.
- Put the sessions in date order, oldest first, and keep only those on or before the as-of date (it is included). Later rows, even when the file has them, must not be used.

## The numbers

Let the closes be the kept prices, the last one being the as-of close.

- **SMA n**: the mean of the last n closes.
- **RSI p** (simple, not Wilder's smoothing): take the last p day-to-day changes (the change into each of the last p sessions from the session before it, so p + 1 closes). Gains are the sum of the positive changes, losses the sum of the sizes of the negative ones. RSI = 100 × gains / (gains + losses). When gains and losses are both 0 (no price moved), RSI is 50.
- **Signal**: `buy` when the as-of close is above the short SMA and the short SMA is above the long SMA; `sell` when the close is below the short SMA and the short SMA is below the long SMA; otherwise `hold`. Compare the unrounded values.

## Output format

End your reply with four lines inside `<answer>` and `</answer>`:

```
SMA 20: 101.37
SMA 50: 98.60
RSI 14: 61.25
Signal: buy
```

The numbers after `SMA` and `RSI` are the windows and period asked for. Each value is rounded to 2 decimals and written with exactly 2 decimals; the signal is `buy`, `sell` or `hold`. Nothing else goes inside the block.
