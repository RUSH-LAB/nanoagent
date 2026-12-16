---
name: replay-trades
description: Replay a trade log in date order and report the final positions, cash, realized profit, fees, turnover, concentration (HHI), cash exposure and rejected trades.
---

# Replaying a trade log

You get a trade log, `trades.csv`, with one row per order: `id`, `date`, `ticker`, `side` (`buy` or `sell`), `qty`, `price` and `fee`, plus, in the message, the starting cash and each ticker's final price. Replay the log and report where it ends.

## Is the log usable

The log is invalid if two rows share an id, the starting cash is zero or less, or a traded ticker has no final price (or one of zero or less). Then report only `Status: invalid-input`.

## Order

Process the rows by date; rows on the same date in order of their id compared as text. The order of the file does not matter.

## Each trade

- Reject a row whose side is neither buy nor sell, or whose quantity or price is zero or less, or whose fee is below zero.
- A buy costs quantity × price + fee: reject it if that is more than the cash at that moment.
- A sell brings in quantity × price − fee: reject it if the quantity is more than the shares held at that moment.
- A rejected row changes nothing. An executed one moves the cash and counts toward fees and turnover.

## Profit

Realized profit is first in, first out: a sale uses up the oldest bought shares first, and each share sold adds its sale price minus its purchase price. Fees are not part of realized profit.

## At the end

- Positions: the shares still held of each ticker (tickers with none left out).
- Fees: the fees of the executed trades.
- Turnover: the sum of quantity × price over executed trades, divided by the starting cash.
- Each position's value is its shares × the ticker's final price. HHI is the sum over positions of (position value / total position value)², or none with no positions.
- Cash exposure: cash / (cash + total position value).

## Output format

End your reply with `<answer>` on a line of its own, then these lines, then `</answer>` on a line of its own:

```
Status: ok
Position: <ticker> <shares>          (one line per position, tickers A to Z)
Cash: <2 decimals>
Realized P&L: <2 decimals>
Fees: <2 decimals>
Turnover: <4 decimals>
HHI: <4 decimals, or none>
Cash exposure: <4 decimals>
Rejected: <the rejected ids separated by ", ", or none>
```

With no positions left there are no `Position` lines at all: the line after `Status: ok` is `Cash`. For an invalid log the block holds only `Status: invalid-input`.
