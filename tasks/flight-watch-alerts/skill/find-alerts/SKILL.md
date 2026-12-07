---
name: find-alerts
description: Work out which price checks of a fare watch send a fare alert for the traveller's target price, from the price tracker's history export.
---

# Fare watch alerts

A traveller watches a route's fare with a target price. The price tracker checks the lowest fare from time to time and logs every check; its export is a CSV with one row per check, oldest first: `Checked at` (local time, `YYYY-MM-DD HH:MM`), `Route`, `Airline` and `Lowest fare (USD)` in whole dollars. The traveller tells you their target. Work out which checks send them an alert.

## When a check alerts

Go through the checks in order, keeping track of the last check that alerted:

1. **Above the target** (the fare is more than the target): no alert, and the alert history resets: forget the last alert.
2. **At or below the target, with no alert since the last reset** (or none yet at all): it alerts.
3. **At or below the target after an alert**: it alerts again only if both hold:
   - the fare is **at least 2% under the last alert's fare** (not the previous check's): fare × 100 is no more than last alert's fare × 98, so $343 after an alert at $350 alerts, $344 does not;
   - **at least 12 hours** have passed since the last alert's check; exactly 12 hours is enough.

   Otherwise no alert, and the last alert stays the one to compare with.

The times are local clock times on the calendar: count the hours between them as written, across midnight, month ends and leap days.

## Output format

End your reply with `<answer>` on a line of its own, then the `Checked at` time of every check that alerts, one per line, oldest first, written as the export writes it (for example `2026-12-01 22:00`), then `</answer>` on a line of its own. If no check alerts, put the single line `No alerts` between `<answer>` and `</answer>` instead.
