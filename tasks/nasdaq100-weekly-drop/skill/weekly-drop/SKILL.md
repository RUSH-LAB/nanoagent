---
name: weekly-drop
description: Find the Nasdaq-100 members that fell 5% or more over the past week, from Nasdaq's member list and each member's historical price export.
---

# Nasdaq-100 members down 5% or more over the past week

Someone asks which Nasdaq-100 stocks fell at least 5% over the past week, as of a moment they tell you in New York time. Call it **the moment**. Answer from the files in the workspace only, never from what you know about markets or live data, and follow every rule below: each one can change the answer.

## The files

- `SODWeightings_YYYYMMDD_NDX.xlsx`: the Nasdaq-100 members as Nasdaq Global Indexes lists them at the start of trading on that date, one row per member (`Company Name`, `Security Symbol`, under a few title rows). Those are the members to check.
- `prices/SYMBOL.csv`: each member's daily prices as nasdaq.com's historical data page exports them (`Date,Close/Last,Volume,Open,High,Low`, newest first, dates as MM/DD/YYYY, prices with a `$` sign). They run past the moment, up to the day they were downloaded.
- `notices.txt`, when there is one: company press releases from around the week, such as stock splits and dividends.

## Finding the week

- Every date in the price exports is a trading session; a date not in them had none (a weekend or a market holiday). A session closes at 4:00 p.m., except the early closes at 1:00 p.m.: the day after Thanksgiving, and December 24 and July 3 when they are trading days.
- A session has closed once its close time on its date has passed; a close at exactly the moment counts as closed.
- **The end session** is the latest session that closed at or before the moment. A session that had not closed by the moment does not count, even though the export has its row.
- **The start session** is the latest session that closed at or before the moment exactly seven days (7 × 24 hours) before the moment: the same clock time, seven calendar days earlier.

The week is never counted in sessions (a week with a holiday has fewer) and never as "the same weekday last week" when that session had not yet closed at that clock time.

## How much each member moved

- A stock's close in a session is its `Close/Last` on that date.
- Nasdaq restates a stock's past prices for every split since, so the exports are already on one share basis: never adjust them for a split, whatever the press releases say. Cash dividends, regular or special, are not adjusted for either, and you don't adjust for them: this is the change in price alone.
- **The change** is (end close − start close) / start close × 100, in percent. Round no intermediate value; round only the change, to two decimals, half away from zero (−4.995 becomes −5.00, −4.994 becomes −4.99).
- A stock **fell 5% or more** exactly when its rounded change is −5.00 or lower.

In your reply, explain briefly how you found the week.

## Output format

Your reply may say anything first, and ends with `<answer>`, then one line for every member that fell 5% or more, then `</answer>`, each on a line of its own and nothing else inside. Each line is the stock's symbol, a space, and its rounded change with exactly two decimals, a hyphen-minus sign (`-`) and a percent sign, in alphabetical order of symbol. If no member fell 5% or more, put nothing between the two lines. For example:

```
<answer>
ABCD -5.00%
EFGH -12.34%
</answer>
```
