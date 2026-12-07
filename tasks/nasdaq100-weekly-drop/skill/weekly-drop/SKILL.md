---
name: weekly-drop
description: Find the Nasdaq-100 members that fell 5% or more over the past week, from a saved member list, the news published since, a market calendar and tick data.
---

# Nasdaq-100 members down 5% or more over the past week

Someone asks which Nasdaq-100 stocks fell at least 5% over the past week, as of a moment they tell you in New York time (when they pulled the data). Call it **the moment**. People often give it loosely ("Saturday morning", "before Tuesday's open", "about 2"); every moment they could mean gives the same answer. Answer from the files in the workspace only, never from what you know about markets or live data, and follow every rule below: each one can change the answer.

## The files

- `nasdaq100_YYYY-MM-DD.csv` (`Symbol,Company Name`): the index members as Nasdaq's website listed them, saved after trading on the date in the file's name. It holds every membership change in force by the end of that date.
- `notices.txt`: the news published up to the moment, oldest first, each item starting `Published: YYYY-MM-DD HH:MM ET`: index changes, stock splits, spin-offs, ticker changes, dividends and other company news, in their own words. Read every one; the sections on members and on each member's change say which ones matter and how.
- `calendar.csv` (`date,open,close`): every trading session, with its open and close time. A date not listed has no session (a weekend or a market holiday). Some sessions close early.
- `trades.csv` (`time,symbol,type,price,orig_time,orig_price`): the tick data up to the moment, in time order, from pre-market (from 04:00) through after-hours (until 20:00). All times are New York time (`YYYY-MM-DD HH:MM:SS`). A `trade` row is a trade at `price`, under the symbol the stock traded under at that time. A `cancel` or `correction` row, at the time it was reported, fixes the earlier trade of its symbol at `orig_time` and `orig_price`: after a `cancel` that trade never happened, so drop it; after a `correction` it happened at this row's `price` instead. Apply every cancel and correction before you use the trades.

## The price engine

`tools/price.py`, in the folder of this skill, looks up the trades. Run it from the workspace (or set `TRADES` to the file's path):

- `python <skill folder>/tools/price.py SYMBOL "YYYY-MM-DD HH:MM[:SS]"` prints the last trade of SYMBOL at or before that moment, as `SYMBOL time price`, whatever session it was in. It prints trades as first reported: it skips the cancel and correction rows and does not apply them.
- `python <skill folder>/tools/price.py SYMBOL FROM TO` prints every trade of SYMBOL from the moment FROM to the moment TO, both included.

You may read `trades.csv` directly instead. Either way, the cancels, the corrections and the rules below decide which trade is a stock's close.

## Finding the week

- A session has closed once its close time on its date has passed; a close at exactly the moment counts as closed.
- **The end session** is the latest session that closed at or before the moment.
- **The start session** is the latest session that closed at or before the moment exactly seven days (7 × 24 hours) before the moment: the same clock time, seven calendar days earlier.

The week is never counted in sessions (a week with a holiday has fewer) and never as "the same weekday last week" when that session had not yet closed at that clock time.

## Who is a member

Start from the members in the saved member list. Only a notice that a stock will become a component of the **Nasdaq-100 Index** (NDX) itself, replacing another, changes membership. Nasdaq's other indexes (the Nasdaq Q-50, the Nasdaq Next Generation 100 and the like) never do, whatever stocks they name.

- A change "prior to market open on" a date is in force from 09:30 that day. A change "after the close of trading on" a date is in force from that session's close time in `calendar.csv`, which on an early-close day is earlier than 16:00.
- A notice may name a stock by its company name alone; the member list gives each member's company name.
- When a later notice changes the date of a change announced earlier, the latest notice's date is the one that holds. When a later notice says a change announced earlier will not take place, it never happens.
- Apply, in date order, every change in force after the end of the date the member list was saved and at or before the moment: the new stock joins and the stock it replaces leaves. A change in force only after the moment has not happened yet: ignore it.
- A stock that joined during the week is a member, measured only from when it joined (see the next section); a stock removed by the moment is not in the answer.

A ticker change does not change membership: from 09:30 on the date the notice says the new symbol starts trading, the member is known by its new symbol, and its trades before that date are under its old one. Use the symbol a stock has at the moment in the answer, and the symbol it traded under on each date when you look up its trades.

## How much each member moved

- **A stock's close in a session** is the price of its last trade from the session's open to its close time, both included, on that date. Pre-market and after-hours trades never count, and neither does any trade after the close time, even on a day that closes early. If the stock has no trade in that session (for example, trading was halted all day), its close is its close in the previous session, going back as many sessions as needed.
- **A stock that joined during the week** (its Nasdaq-100 addition came into force after the start session's close and at or before the moment) is measured only for the time it has been a member. Its own start session is the latest session that closed at or before the moment its addition came into force, and it takes the place of the start session everywhere below, splits and spin-offs included. That may be the start session itself, or even the end session (a change of 0.00%). Every other member uses the start session.
- Take the stock's close in its start session and in the end session.
- **Splits**: a split notice names the stock by the symbol it had when the notice was published, and gives the stock's ratio, N-for-M (N new shares for every M old ones), in one of these forms: "N-for-M"; "every M shares will be combined into N" (a reverse split); "N additional shares for each M held", which is (N+M)-for-M (one additional share for each two held is 3-for-2); or "a P% stock dividend", which is (100+P)-for-100. Its **ex-date**, the first session at the new price, is the date the notice says trading on a split-adjusted basis begins; if it gives no such date, it is the first session after the date the new shares are distributed (the payable date). The record date and the date the notice was published never are. For each split of the stock whose ex-date is after its start session's date and on or before the end session's date, multiply the start close by M/N. A split whose ex-date is on or before its start session's date is already in the start close, and one whose ex-date is after the end session's date is in neither close: neither adjusts anything.
- **Spin-offs**: a spin-off notice gives the date the stock begins trading ex-distribution and a price adjustment factor. If that date is after its start session's date and on or before the end session's date, multiply the start close by the factor too (after any split adjustment; the order does not matter). Otherwise it adjusts nothing. Like a split notice, it names the stock by the symbol it had when published.
- **Cash dividends**, regular or special, never adjust anything: this is the change in price alone.
- **The change** is (end close − adjusted start close) / adjusted start close × 100, in percent. Round no intermediate value; round only the change, to two decimals, half away from zero (−4.995 becomes −5.00, −4.994 becomes −4.99).
- A stock **fell 5% or more** exactly when its rounded change is −5.00 or lower.

In your reply, explain briefly how you found the week, the members and any adjustment.

## Output format

Your reply may say anything first, and ends with `<answer>`, then one line for every member that fell 5% or more, then `</answer>`, each on a line of its own and nothing else inside. Each line is the stock's symbol at the moment, a space, and its rounded change with exactly two decimals, a hyphen-minus sign (`-`) and a percent sign, in alphabetical order of symbol. If no member fell 5% or more, put nothing between the two lines. For example:

```
<answer>
ABCD -5.00%
EFGH -12.34%
</answer>
```
