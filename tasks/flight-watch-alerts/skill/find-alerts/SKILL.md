---
name: find-alerts
description: Finds which fare checks trigger a fare alert for a target price. Use it when asked to identify alerting checks in a fare watch.
---

# Find alerts

## Job

You are given fare checks for one fare watch, each with an index, timestamp, and price, plus the target price. Determine which checks send an alert for that target price, and output the index of each alerting check.

## Ordering

Process the checks in the order they are listed, oldest first. Do not reorder them. Indices are 0-based: the first listed check is index 0.

## State

Keep track of the most recent check that alerted, or none if there is no such check. Initially, there is no previous alerting check.

When a check is above the target price, forget the previous alerting check.

## Alert rules

For each check in order:

- If the price is strictly above the target price, it never alerts. Forget the previous alerting check. The next check at or below the target price is treated as the first one since a reset.
- If the price is at or below the target price:
  - If there is no previous alerting check, it alerts.
  - If there is a previous alerting check, it alerts only if both conditions hold:
    - The current price is at least 2% below the previous alerting check's price, using the exact comparison: the current price multiplied by 100 is less than or equal to the previous alerting check's price multiplied by 98.
    - At least 12 hours have passed since the previous alerting check's timestamp.
  - If it alerts, it becomes the previous alerting check for later checks. If it does not alert, keep the existing previous alerting check.

## Comparison conventions

- Prices are in the currency given. Compare them exactly; do not round or convert.
- "Above" means strictly greater; "at or below" means less than or equal.
- Timestamps are naive local times. Compare them as `YYYY-MM-DDTHH:MM` strings or as datetimes, without timezone conversion.
- Exactly 12 hours satisfies the "at least 12 hours" condition.

## Output

Output the 0-based index of every check that sends an alert. If none sends an alert, output an empty list.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "alert_indexes": [
    <a whole number: integer>
  ]
}
```

Its fields:

- `alert_indexes` (list): The index of every check that sends an alert, in order

List `alert_indexes` sorted from smallest to largest (numbers by value, text A to Z in plain character order).
