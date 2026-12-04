---
name: revise-policy
description: Selects a signal-confidence threshold from mature calibration feedback using deterministic error costs. Use it when asked to choose the best threshold.
---

# Revise policy

## Objective

Given a set of feedback rows and a list of candidate thresholds, choose the candidate with the smallest total cost, using only the eligible calibration rows. Ignore all other rows.

## Eligible rows

- Each row has an ID, a split, a signal strength, a correctness result, and a resolution time.
- A row is eligible only if:
  - its split is "calibration", and
  - its resolution time is on or before the cutoff time. The cutoff is inclusive.
- All times are UTC.
- Rows in any other split, and rows that resolve after the cutoff, are ignored for both cost and ID collection.

## Cost for each candidate threshold

For each candidate threshold, work out the total cost over all eligible rows:

- If a row's signal strength is below the candidate threshold, add 1.
- Otherwise:
  - if the row's correctness result is true, add 0;
  - if the row's correctness result is false, add 3.

All costs are whole numbers. Use exact arithmetic; do not round.

The input includes an always-abstain candidate threshold. For that candidate, every eligible row has signal strength below it, so the total cost equals the number of eligible rows.

## Choosing the threshold

Evaluate every candidate threshold given in the input.

The chosen threshold is the candidate with the smallest total cost.

If several candidates are tied for the smallest cost:

1. Prefer the candidate whose threshold has the smallest absolute difference from the current threshold.
2. If still tied, prefer the smallest threshold.

## Result details

- For each candidate threshold, record its total cost. List these costs in ascending threshold order.
- Collect the IDs of all eligible rows and sort them lexicographically.

All needed data is in the input; no external calls are required.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "chosen_threshold": <a whole number: minimum cost; ties minimize change then threshold>,
  "losses": [
    {
      "threshold": <a whole number: candidate threshold>,
      "cost": <a whole number: total mature calibration cost>
    }
  ],
  "evidence_ids": [
    "<string>"
  ]
}
```

Its fields:

- `chosen_threshold` (whole number): Minimum cost; ties minimize change then threshold
- `losses` (list): Costs in ascending threshold order
  - `threshold` (whole number): Candidate threshold
  - `cost` (whole number): Total mature calibration cost
- `evidence_ids` (list): Sorted mature calibration feedback IDs
