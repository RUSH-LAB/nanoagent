---
name: derive-signals
description: Computes cutoff-safe moving averages and a simple RSI from daily closing prices. Use it when asked for indicator values through a given date.
---

# Derive signals

## Input data

The message contains all needed data as daily records. Each record has a date and a closing price. The records are strictly chronological and unique, and every closing price is positive.

Use only records whose date is on or before the cutoff date. The cutoff is inclusive, so later records are ignored.

## Short and long moving averages

For the short moving average, take the most recent included records, using as many records as the short averaging window specifies. Average their closing prices arithmetically.

For the long moving average, do the same with the long averaging window.

## RSI

For the RSI, look only at the included records. From the most recent included records, take one more record than the RSI period. Form consecutive differences between those closing prices.

- Sum the positive differences as gains.
- Sum the absolute values of the negative differences as losses.
- The RSI is 100 × gains / (gains + losses).
- If gains plus losses is zero, the RSI is 50.

## Signal

The latest close is the closing price of the most recent included record.

- Buy if the latest close is greater than the short moving average, and the short moving average is greater than the long moving average.
- Sell if the latest close is less than the short moving average, and the short moving average is less than the long moving average.
- Otherwise, the signal is hold.

Write the signal as one of the lowercase words `buy`, `sell` or `hold`.

## General rules

Leave numeric results with full precision; do not round. Numeric results are compared with a small tolerance, so preserve the calculated values as exactly as possible.

Return all requested values. Do not calculate portfolio returns, allocations, or investor constraints.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "sma_short": <a number: arithmetic mean over the last short_window closes>,
  "sma_long": <a number: arithmetic mean over the last long_window closes>,
  "rsi": <a number: 100*gains/(gains+losses); flat prices yield 50>,
  "signal": "<one of buy, sell, hold>"
}
```

Its fields:

- `sma_short` (number): Arithmetic mean over the last short_window closes
- `sma_long` (number): Arithmetic mean over the last long_window closes
- `rsi` (number): 100*gains/(gains+losses); flat prices yield 50
- `signal` (text): `buy`, `sell` or `hold`, lowercase
