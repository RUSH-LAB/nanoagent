---
name: allocate-stock
description: Allocates a requested shipment from unexpired lots in first-expiring-first-out order and reports any remaining shortage. Use it when asked to fulfill a shipment from dated lots.
---

# Allocate stock

## Job

Allocate a requested whole-number shipment from the available lots, using only unexpired lots and consuming them in first-expiring-first-out order. If the eligible lots cannot fill the request, record the unfilled shortage. All quantities are whole units; do not round or split them.

## Input and computations

The message gives the requested quantity, the shipping day, and each lot's identifier, expiry day, and number of units. Use your own shell or Python tools and no other data source.

## Eligibility

A lot is eligible if its expiry day is on or after the shipping day. Ignore lots that have expired and lots with zero available units. If the requested quantity is zero, no lot is consumed.

## Ordering

Sort the eligible lots with positive units by expiry day ascending. When two lots have the same expiry day, order them by identifier ascending, comparing identifiers as plain strings.

## Consumption

Consume the sorted lots in that order. From each lot, take as many units as remain of the requested quantity, but never more than the lot's available units. Stop once the requested quantity has been fully allocated. Omit from the allocation any lot from which zero units were taken.

## Shortage

After all eligible lots have been consumed, the shortage is the requested quantity minus the total units taken from all eligible lots. If that difference is negative, set the shortage to zero. If there are no eligible lots, the shortage is the entire requested quantity.

## Output file

Write the allocation as a new UTF-8 JSON file at the path the user gives, creating its folder if needed; never overwrite an existing file there.

The file holds an object with exactly the keys `records` and `total`. `records` is an array in allocation order; each element has exactly the keys `lot_id` (the lot's identifier) and `units` (the positive whole number of units taken from it). `total` is the whole-number shortage.

`answer.json` repeats the same records and total, and its `path` is the allocation file's path, exactly as the user wrote it.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "path": "<the path of the file you wrote besides answer.json, relative to your working directory, such as reports/x.json (never absolute)>",
  "records": [
    {
      "lot_id": "<allocated lot identifier>",
      "units": <a whole number: positive quantity taken from the lot>
    }
  ],
  "total": <a whole number: unfilled units after consuming all eligible lots>
}
```

Its fields:

- `path` (text): The allocation file's path, as the user wrote it
- `records` (list): Complete ordered task results
  - `lot_id` (text): Allocated lot identifier
  - `units` (whole number): Positive quantity taken from the lot
- `total` (whole number): Unfilled units after consuming all eligible lots
