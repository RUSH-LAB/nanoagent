---
name: weekly-drop
description: Find the Nasdaq-100 members that fell 5% or more over the past week, from a pinned member list, index changes, corporate actions, a market calendar and a trade tape.
---

# Nasdaq-100 members down 5% or more over the past week

Someone asks which Nasdaq-100 stocks fell at least 5% over the past week, as of a moment they give: a date and a time of day, always New York time. Call it **the moment**. Answer from the files in the workspace only, never from what you know about markets or live data, and follow every rule below: each one can change the answer.

## The files

- `constituents.json`: the index members as of the time `as_of`: `{"as_of": "YYYY-MM-DD HH:MM", "members": [{"symbol", "company"}, ...]}`.
- `index_changes.csv` (`effective,action,symbol,company`): each change to the index, effective at the time `effective`. `action` is `add` (the stock joins) or `remove` (it leaves).
- `corporate_actions.csv` (`date,symbol,action,value`), each row under the symbol the stock had on `date`:
  - `split`, value `N-for-M`: every M old shares became N new ones. `date` is the ex-date, the first session that trades at the new price.
  - `rename`, value the new symbol: `date` is the first day the stock trades under the new symbol; before it, it traded under `symbol`.
  - `cash_dividend`, value the amount per share in dollars.
- `calendar.csv` (`date,open,close`): every trading session, with its open and close time. A date not listed has no session (a weekend or a market holiday). Some sessions close early.
- `trades.csv` (`time,symbol,price`): every trade, in time order, from pre-market (from 04:00) through after-hours (until 20:00), under the symbol the stock traded under at that time. All times are New York time (`YYYY-MM-DD HH:MM:SS`).

## The price engine

`tools/price.py`, in the folder of this skill, looks up the tape. Run it from the workspace (or set `TRADES` to the tape's path):

- `python <skill folder>/tools/price.py SYMBOL "YYYY-MM-DD HH:MM[:SS]"` prints the last trade of SYMBOL at or before that moment, as `SYMBOL time price`, whatever session it was in.
- `python <skill folder>/tools/price.py SYMBOL FROM TO` prints every trade of SYMBOL from the moment FROM to the moment TO, both included.

You may read `trades.csv` directly instead. Either way, the rules below decide which trade is a stock's close.

## Step 1: the week

- A session has closed once its close time on its date has passed; a close at exactly the moment counts as closed.
- **The end session** is the latest session that closed at or before the moment.
- **The start session** is the latest session that closed at or before the moment exactly seven days (7 × 24 hours) before the moment: the same clock time, seven calendar days earlier.

The week is never counted in sessions (a week with a holiday has fewer) and never as "the same weekday last week" when that session had not yet closed at that clock time.

## Step 2: the members

Start from the members in `constituents.json`. Apply, in order of `effective`, every index change effective after `as_of` and at or before the moment: add the stock, or remove it. A change effective after the moment has not happened yet: ignore it. A stock that joined during the week is a member and is measured over the whole week like every other member; a stock removed by the moment is not in the answer.

A rename does not change membership: from its date on, the member is known by its new symbol. Use the symbol a stock trades under at the moment in the answer, and the symbol it traded under on each date when you look up its trades.

## Step 3: each member's change

- **A stock's close in a session** is the price of its last trade from the session's open to its close time, both included, on that date. Pre-market and after-hours trades never count, and neither does any trade after the close time, even on a day that closes early. If the stock has no trade in that session (for example, trading was halted all day), its close is its close in the previous session, going back as many sessions as needed.
- Take the stock's close in the start session and in the end session.
- **Splits**: for each split of the stock whose date is after the start session's date and on or before the end session's date, multiply the start close by M/N (for `N-for-M`). A split dated on or before the start session's date is already in the start close, and one dated after the end session's date is not in either close: neither adjusts anything.
- **Cash dividends** never adjust anything: this is the change in price alone.
- **The change** is (end close − adjusted start close) / adjusted start close × 100, in percent. Round no intermediate value; round only the change, to two decimals, half away from zero (−4.995 becomes −5.00, −4.994 becomes −4.99).
- A stock **fell 5% or more** exactly when its rounded change is −5.00 or lower.

## Your reply

Explain briefly how you found the week, the members and any adjustment, then end the reply with `<answer>`, then the symbols of every member that fell 5% or more, one per line, in alphabetical order, then `</answer>`, each on a line of its own and nothing else inside. If no member fell 5% or more, put nothing between the two lines. For example:

```
<answer>
ABCD
EFGH
</answer>
```
