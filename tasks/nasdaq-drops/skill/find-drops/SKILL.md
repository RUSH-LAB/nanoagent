---
name: find-drops
description: Finds Nasdaq-100 stocks that fell at least a given percentage over a trading window. Use when asked for stocks with a minimum decline.
---

# Find drops

## Objective
Identify every Nasdaq-100 stock whose price dropped by at least a specified percentage over a given number of trading days ending on a particular date.

## Input Data
You will receive, in plain English, the following details:
- The last trading day of the window (a calendar date).
- The number of trading days in the window (a positive whole number).
- The minimum drop percentage (a positive number, for example 5.0 means a fall of 5% or more).

You will also be given a complete list of entries, one for each current Nasdaq-100 stock. Each entry contains:
- The stock’s ticker symbol.
- The company’s name.
- The start date of the window (the trading day that is the given number of trading days before the last trading day).
- The closing price on that start date (in dollars).
- The closing price on the last trading day (in dollars).
- The percent change from the start price to the end price, rounded to two decimal places.

The list covers every current member of the index; no stock is missing.

## Filtering Criteria
- Use the percent change exactly as provided (already rounded to two decimal places).
- A stock qualifies if its percent change is **less than or equal to** the negative of the minimum drop percentage. For instance, if the minimum drop percentage is 5.0, include any stock whose percent change is −5.0 or lower (i.e., ≤ −5.0).
- Include every stock that meets this threshold and do not add any that do not.

## Ordering the Results
- Sort the qualifying stocks by their percent change from lowest (most negative, meaning the largest drop) to highest.
- If two or more stocks have exactly the same percent change, sort those by their ticker symbols in alphabetical order (standard lexicographic order).

## Procedure
1. Read the last trading day, the number of trading days, and the minimum drop percentage from the provided information.
2. Examine each stock’s percent change and keep only those that satisfy the criterion described above.
3. Arrange the kept stocks according to the ordering rule.
4. In your final answer, report the last trading day, the number of trading days, and the minimum drop percentage exactly as given, along with the ordered list of qualifying stocks. For each qualifying stock, reproduce its symbol, name, start date, start price, end price, and percent change exactly as they appeared in the input, without any modification. Copy each name character for character, stray spaces included: a name may end in a space just before the comma that follows it, and that space is part of the name.

You may use any computational aids (such as a shell or Python) to parse, filter, or sort the data as you see fit.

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
