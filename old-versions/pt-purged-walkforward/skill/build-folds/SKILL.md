---
name: build-folds
description: Builds chronological train, validation, and test folds with label-maturity purging and embargo gaps. Use it when asked to create rolling evaluation splits from dated sessions.
---

# Build folds

## Task

You are given a chronological list of exchange sessions and the split parameters: the number of training sessions, the number of validation sessions, the number of test sessions, the label horizon, and the embargo. Build complete rolling train/validation/test folds with label-maturity purging and embargo sessions.

## Definitions

- Label horizon: the number of sessions after a period during which labels are still maturing.
- Embargo: an additional number of sessions to omit after the label horizon.
- Gap = label horizon + embargo. Use the same gap for both omitted periods.

## Completeness

Use 0-based indexing. A fold starting at index `start` is complete only when:

`start + number of training sessions + number of validation sessions + number of test sessions + 2 * gap <= total number of sessions`

If this condition fails for the next `start`, stop; do not include an incomplete tail.

## Generating the folds

Generate folds for starts in this order: `start = 0`, then `start = number of test sessions`, then `start = 2 * number of test sessions`, and so on, while the completeness condition holds. Preserve this order.

For each `start`:

- Training sessions are the next segment whose length is the number of training sessions, beginning at `start`.
- Then omit `gap` sessions.
- Validation sessions are the next segment whose length is the number of validation sessions.
- Then omit another `gap` sessions.
- Test sessions are the next segment whose length is the number of test sessions.

The omitted gap sessions are not included in any of the three segments. Keep the exact date strings and their original order.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "folds": [
    {
      "train": [
        "<string>"
      ],
      "validation": [
        "<string>"
      ],
      "test": [
        "<string>"
      ]
    }
  ]
}
```

Its fields:

- `folds` (list): All complete rolling folds, omitting incomplete tails
  - `train` (list): Training sessions
  - `validation` (list): Validation sessions
  - `test` (list): Test sessions
