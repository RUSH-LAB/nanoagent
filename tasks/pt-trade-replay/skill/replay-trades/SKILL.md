---
name: replay-trades
description: Replays a trade log in date order and reports final positions, cash, realized profit, total fees, turnover, concentration, cash exposure, and rejected trades. Use it when asked for those outcomes.
---

# Replay trades

## Goal

Replay the supplied trade log in chronological order, execute only valid trades, and compute all requested financial results from the rules below.

## Ordering

- Sort the trade entries by date.
- If two or more entries have the same date, sort them by their identifier, compared as text.
- The order the entries are presented in is not the processing order.

## Validity of the whole log

- The log is invalid if any two trade entries have the same identifier, if starting cash is zero or less, or if any ticker that is traded in the log has no final price.
- For an invalid log, the status is invalid-input, positions are empty, every numeric result is null, and the rejected-trade identifier list is empty.
- Otherwise the status is ok.

## Executing each trade

- A buy costs quantity × price + fee. Reject it if that cost is greater than the cash available at that time.
- A sell brings quantity × price − fee. Reject it if the quantity exceeds the shares held at that time.
- Reject a row also if it is marked as neither buy nor sell, if quantity is zero or less, if price is zero or less, or if fee is less than zero.
- A rejected trade changes nothing: cash, fees, turnover, and realized profit are unaffected.
- Rejected trade identifiers are recorded once each; no identifier is repeated.

## Profit and fees

- Realized profit is FIFO: a sale consumes the oldest buy lots first, and each consumed share contributes the sale price minus its purchase price.
- Fees are not included in realized profit.
- Total fees is the sum of fees from executed trades only.

## End-of-log statistics

- Turnover is the sum over executed trades of quantity × price, divided by starting cash.
- For each remaining position, position value is shares × that ticker's final price.
- Report only tickers with shares still held.
- HHI is the sum, over remaining positions, of (position value / total position value)^2. With no remaining positions, HHI is null.
- Cash exposure is cash / (cash + total position value).

## Rounding

- Round cash, realized profit, and total fees to 2 decimal places.
- Round turnover, HHI, and cash exposure to 4 decimal places.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value.

```json
{
  "case": "<one of main, all-rejected, same-day, bad-rows, duplicate-ids>",
  "status": "<one of ok, invalid-input>",
  "positions": {
    "<key>": "<a whole number, not text: integer>"
  },
  "cash": "<a number, not text: cash at the end, 2 decimals; null when invalid-input, or null>",
  "realized_pnl": "<a number, not text: fIFO realized profit before fees, 2 decimals; null when invalid-input, or null>",
  "total_fees": "<a number, not text: fees of the executed trades, 2 decimals; null when invalid-input, or null>",
  "turnover": "<a number, not text: executed traded value / initial cash, 4 decimals; null when invalid-input, or null>",
  "hhi": "<a number, not text: sum of squared position value weights at final prices, 4 decimals; null with no positions or when invalid, or null>",
  "cash_exposure": "<a number, not text: cash / (cash + position value), 4 decimals; null when invalid-input, or null>",
  "rejected_trade_ids": [
    "<string>"
  ]
}
```

Its fields:

- `case` (one of `main`, `all-rejected`, `same-day`, `bad-rows`, `duplicate-ids`): The case this report is for, copied from the task
- `status` (one of `ok`, `invalid-input`): ok, or invalid-input when the log breaks the input rules
- `positions` (object): Ticker to shares held at the end; leave out tickers with 0 shares; {} when invalid-input
  - each key maps to a whole number
- `cash` (number or null): Cash at the end, 2 decimals; null when invalid-input
- `realized_pnl` (number or null): FIFO realized profit before fees, 2 decimals; null when invalid-input
- `total_fees` (number or null): Fees of the executed trades, 2 decimals; null when invalid-input
- `turnover` (number or null): Executed traded value / initial cash, 4 decimals; null when invalid-input
- `hhi` (number or null): Sum of squared position value weights at final prices, 4 decimals; null with no positions or when invalid
- `cash_exposure` (number or null): cash / (cash + position value), 4 decimals; null when invalid-input
- `rejected_trade_ids` (list): The ids of the trades that were not executed; [] for none or when invalid-input

List `rejected_trade_ids` sorted from smallest to largest (numbers by value, text A to Z in plain character order).
