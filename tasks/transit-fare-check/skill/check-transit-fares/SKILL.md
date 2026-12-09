---
name: check-transit-fares
description: Work out what a rider should have paid from their transit card's trip history and the agency's fare rules, with transfers, peak fares and fare caps, and how much they were overcharged.
---

# Check what a transit card should have been charged

A rider gives you their transit card's history, downloaded from the agency's card website (`trip-history.csv`), and the agency's fare rules (`fares.txt`). They want to know what their rides should have cost under those rules, and whether the card was charged more than that. Work in whole cents so nothing is lost to rounding.

## The trip history

One row per card transaction, with the columns `Date` (month/day/year), `Time` (like `7:42 AM`), `Transaction`, `Location`, `Amount` (dollars, negative for money taken off the card) and `Balance`. Some agencies list the newest row first, others the oldest: put the rows in order of date and time yourself.

Only `Bus Fare` and `Rail Fare` rows are taps, a ride the rider boarded. Every other row (adding value, an autoload, a balance transfer) is not a ride: leave it out entirely. The amount the card was **charged** for a tap is its `Amount` without the minus sign, which can be `0.00`.

## The fare rules

`fares.txt` gives the agency's numbers as lines like these. A line the agency leaves out means that rule doesn't exist there.

- `Bus: $2.00`, the bus fare.
- `Rail: $2.75 ($3.50 at peak times)`, the rail fare, and its peak fare when there is one.
- `Peak times: weekdays 6:30 AM to 9:00 AM and 4:00 PM to 6:30 PM`. Without it, rail is never at peak.
- `Transfers: up to 2 within 120 minutes of your first tap`. Without it, there are no transfers: every tap pays its full fare.
- `Daily cap: $6.00` and `Weekly cap: $24.00 (Monday through Sunday)`. Without one, there is no cap of that kind.
- `Service day: a tap before 3:00 AM counts toward the day before`. Without it, a service day is the calendar day.
- `Repeat taps: a second tap at the same stop within 10 minutes is free`.
- `Holidays (off-peak fares all day): November 26, 2026; December 25, 2026`.

## Working out each tap's fare

Go through the taps in time order.

1. **Service day.** A tap belongs to its calendar date, except that a tap earlier in the morning than the service-day time belongs to the day before. Its service week is the Monday-to-Sunday week of its service day. Caps go by service day and service week; peak times and holidays go by the tap's own calendar date and clock time.
2. **Repeat taps.** A tap at exactly the same `Location` as the rider's previous tap, no more than the repeat time after it, is a repeat: it costs nothing and is otherwise ignored. It doesn't start a trip, doesn't count as a transfer and isn't "the previous tap" for the next one, which compares with the last tap that was not a repeat.
3. **Full fare.** A bus tap's full fare is the bus fare. A rail tap's is the peak fare when its date is a weekday (Monday to Friday) that isn't a listed holiday and its time is inside a peak window, the window's start included and its end not (at 9:00 AM sharp the peak is over); otherwise it is the rail fare.
4. **Trips and transfers.** A tap starts a new trip unless it can be a transfer on the current trip. It is a transfer when its time is no more than the transfer time after the trip's **first** tap (not its latest one) and the trip has used fewer transfers than allowed. A transfer pays only what its full fare is above the highest full fare already paid on the trip, or nothing when it isn't above it: a bus-to-rail transfer pays the difference, a rail-to-bus transfer is free. A tap that starts a trip pays its full fare.
5. **Caps.** What a tap pays after step 4 is then cut so the rider's total for its service day never goes over the daily cap, and the total for its service week never goes over the weekly cap. Step 4 compares full fares, never the capped amounts actually paid.

Count only what the history shows: nothing before its first row was charged.

## The totals

- Each service day's amount is what its taps should have paid.
- **Should have paid** is all of those added up; **charged** is all the taps' charged amounts added up.
- The **refund** is charged minus should have paid when the card was charged more, and `0.00` when it was charged the right amount or less: an agency doesn't take back an undercharge.

## Output format

End your reply with `<answer>`, then one line per service day that has at least one tap (repeats included), oldest first, written as the date in year-month-day form, a colon and the amount it should have cost, then the three totals, then `</answer>`, each on its own line. Amounts are dollars with exactly two decimals and no `$` sign:

```
<answer>
2026-11-02: 6.00
2026-11-03: 4.75
Should have paid: 10.75
Charged: 13.50
Refund: 2.75
</answer>
```

Leave `trip-history.csv` and `fares.txt` as they are.
