---
name: check-transit-fares
description: Work out what a transit card should have been charged each travel day, from its trip history and the network's fares page, with peak fares, transfers, refunds and daily and weekly caps.
---

# Checking a transit card's charges

You get a card's trip history, exported from the transit app, and the network's fares page. Each row of the history is one leg: the date, the time it started, the mode (bus, train or ferry), where it went from and to, the number of zones and its status. Take the fares, the peak times, the transfer time and the caps from the fares page; the rules for using them are below. Work in whole cents.

## A leg's fare

Each leg costs the fare table's price for its mode and number of zones: the peak price if it starts in a peak window on a weekday (Monday to Friday), otherwise the off-peak price. A window includes its starting minute and excludes its ending minute: with peak from 7:00 am to 9:00 am, a leg at 7:00 is peak and one at 9:00 is off-peak. Weekends are off-peak all day.

A leg whose status is `Refunded` costs nothing and is not part of any journey. Leave it out entirely.

## Journeys

Changing vehicles doesn't mean paying again. Go through the legs that aren't refunded in time order. A leg that starts no more than the transfer time after the start of the current journey's first leg belongs to that journey; exactly at the limit still counts. Otherwise it starts a new journey. The limit is always measured from the first leg, never from the leg just before, so a chain of short hops can't stretch a journey. A journey costs the fare of its dearest leg, and it belongs to the day its first leg started.

## Caps

1. **Daily cap.** A day's charge is the sum of the costs of its journeys, but never more than the daily cap.
2. **Weekly cap.** Weeks run Monday to Sunday. Going through the days in order, a day is charged at most what is left of the weekly cap after the earlier days of the same week. Once the week's cap is reached, the rest of that week costs nothing.

The trip history is all the travel there was on the card: a week that starts before the history does counts only the days in the history.

## Output format

End your reply with `<answer>`, then one line per travel day, oldest first, then a total line, then `</answer>`, each on a line of its own. A travel day is a date with at least one leg that isn't refunded; leave out every other date. Amounts are dollars with exactly two decimals and no currency sign, and a travel day the weekly cap makes free is `0.00`:

```
<answer>
2026-09-08: 12.40
2026-09-09: 4.20
Total: 16.60
</answer>
```

Dates are written `YYYY-MM-DD`. The total is the sum of the day lines.
