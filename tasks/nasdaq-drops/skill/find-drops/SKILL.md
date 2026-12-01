---
name: find-drops
description: Finds and lists the Nasdaq-100 stocks that dropped at least a given percentage over a trading-day window. Use it when asked which stocks fell a certain amount.
---

# Find drops

## Task
Given a window of trading days ending on a specified trading day, and a required minimum percentage drop, list every current Nasdaq-100 stock whose percentage change over that window is a drop of at least that size.

## Input
The case provides: the window's last trading day, the number of trading days in the window, the minimum drop percent (a positive number), and a list of all current stocks in the index. For each stock, the list gives its symbol, name, the trading day the window starts on, the closing price on that start day, the closing price on the ending day, and the change in percent over the window (already computed to two decimals).

## Rules
- A stock qualifies as a drop when its change in percent is the negative of the minimum drop percent or lower (i.e., the change is -5.00 or less if the minimum is 5). More negative means a larger drop.
- For each qualifying stock, include its symbol, name, start date, start close, end close, and change percent exactly as given in the input. Do not round, convert, or modify them.
- Sort the qualifying stocks by the size of the drop: the largest drop first, which is the stock with the lowest (most negative) change in percent. If two or more stocks have the same change in percent, break the tie by sorting their symbols in ascending alphabetical order (A before Z).
- The ending date, the number of days, and the minimum drop percent are exactly as provided in the case; do not alter them.
- The window's number of days is a whole number (e.g., 5 for a week). The start date is the trading day that many days before the ending day, and it is provided in the input.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value.

```json
{
  "as_of": "<the window's last trading day, as given>",
  "days": "<a whole number, not text: the window's trading days, as given>",
  "min_drop_percent": "<a number, not text: the drop that counts, as given>",
  "drops": [
    {
      "symbol": "<the stock's Nasdaq symbol>",
      "name": "<the company's name, as Nasdaq lists it>",
      "start_date": "<the trading day the window starts on, YYYY-MM-DD>",
      "start_close": "<a number, not text: the closing price on start_date, in dollars>",
      "end_close": "<a number, not text: the closing price on as_of, in dollars>",
      "change_percent": "<a number, not text: the change from start_close to end_close in percent, to 2 decimals>"
    }
  ]
}
```

Its fields:

- `as_of` (text): The window's last trading day, as given
- `days` (whole number): The window's trading days, as given
- `min_drop_percent` (number): The drop that counts, as given
- `drops` (list): Every current Nasdaq-100 stock whose change_percent is -min_drop_percent or lower, largest drop first, ties by symbol
  - `symbol` (text): The stock's Nasdaq symbol
  - `name` (text): The company's name, as Nasdaq lists it
  - `start_date` (text): The trading day the window starts on, YYYY-MM-DD
  - `start_close` (number): The closing price on start_date, in dollars
  - `end_close` (number): The closing price on as_of, in dollars
  - `change_percent` (number): The change from start_close to end_close in percent, to 2 decimals
