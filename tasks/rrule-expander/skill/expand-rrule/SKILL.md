---
name: expand-rrule
description: Expands a daily recurrence rule into exact date-time occurrences. Use it when asked to generate occurrence times from a daily schedule.
---

# Expand rrule

## Task

Expand a supported daily recurrence rule into deterministic date-time occurrences. Work from the values supplied in the message; you may use a shell or Python for date arithmetic.

## Date-time form

All date-times are floating: no trailing `Z` and no UTC offset. Use the same floating form for every date-time. Format every date-time as `YYYYMMDDTHHMMSS`.

## Supported recurrence parts

Only these parts are supported:

- `FREQ=DAILY`
- `INTERVAL` (defaults to 1 if absent)
- `COUNT`
- `UNTIL`

`COUNT` and `UNTIL` are mutually exclusive. A rule with an unsupported part, or with both `COUNT` and `UNTIL`, is not a supported daily rule and must not be expanded.

## Expansion procedure

1. Set the current date-time to the start date-time.
2. Stop if the current date-time is later than the end of the expansion window. Do not generate occurrences after the window end.
3. If `UNTIL` is present, stop if the current date-time is later than `UNTIL`. `UNTIL` is inclusive, so an occurrence equal to `UNTIL` is generated.
4. Count this occurrence toward `COUNT`, if `COUNT` is present. This includes occurrences before the window start.
5. If the current date-time is at or after the window start and at or before the window end, add it to the collected list.
6. If `COUNT` is present and the number of generated occurrences equals `COUNT`, stop.
7. Otherwise, add `INTERVAL` days to the current date-time and repeat from step 2.

The expansion window is inclusive on both ends.

## Output limit and truncation

The output limit is an integer from 1 through 1000 inclusive.

After generation finishes, keep only the first output-limit occurrences from the collected list. The returned count is the number of occurrences actually returned, not the number of matching occurrences that exist in the window. The truncation flag is true exactly when there are more occurrences in the window after the first output-limit occurrences; otherwise it is false.

## Normalized rule

Produce the normalized rule in this canonical order:

- `FREQ=DAILY`
- `;INTERVAL=n` only when `n` is not 1
- `;COUNT=n` when `COUNT` is present
- `;UNTIL=YYYYMMDDTHHMMSS` when `UNTIL` is present

Use the same date-time form for `UNTIL` as the input. If neither `COUNT` nor `UNTIL` is present, the normalized rule is just `FREQ=DAILY`.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "occurrences": [
    "<string>"
  ],
  "total_count": <a whole number: number of occurrences returned in this response>,
  "truncated": <true or false: true when additional matching occurrences exist in the requested window beyond the output limit>,
  "normalized_rrule": "<canonical supported RRULE with FREQ first and optional INTERVAL, COUNT, or UNTIL afterward>"
}
```

Its fields:

- `occurrences` (list): Ordered RFC 5545 basic DATE-TIME occurrence strings within the inclusive window
- `total_count` (whole number): Number of occurrences returned in this response
- `truncated` (true or false): True when additional matching occurrences exist in the requested window beyond the output limit
- `normalized_rrule` (text): Canonical supported RRULE with FREQ first and optional INTERVAL, COUNT, or UNTIL afterward
