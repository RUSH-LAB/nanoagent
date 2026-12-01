---
name: find-slots
description: Finds all grid-aligned meeting slots within a daily window that avoid blocked intervals. Use when asked for available times.
---

# Find slots

## Job

Find every grid-aligned meeting slot that fits inside a given daily window and avoids every blocked interval. The message supplies the window's start and end minutes, the spacing between candidate starts, the slot duration, the blocked intervals, and the path to save the slots to. Compute the answer yourself; use a shell, Python, or another tool as needed.

## Time rules

- Work in whole minutes from 0 (midnight) to 1440 (24:00).
- All intervals are half-open: `[start, end)` includes the start minute and excludes the end minute. Intervals that only touch at an endpoint do not overlap.
- A zero-width interval is empty and blocks or occupies no time.
- A candidate slot begins at the window's start plus a non-negative integer multiple of the spacing. Its end is its start plus the slot duration.
- A slot is valid only if its end is not after the window's end and its own half-open interval has no overlap with any blocked interval.

## Computing and ordering

- Generate candidate starts in increasing order of the integer multiplier, starting at zero, and check all candidates whose start minute is at or before the window's end.
- For each candidate, compute its end and test whether it is fully inside the window and avoids all blocked intervals.
- Collect every valid slot in ascending start order. The count of collected slots is the total.

## Writing the slots file

- Write the slots as a new UTF-8 JSON file at the path the user gives, creating its folder if needed; never overwrite an existing file there.
- The file holds an object with exactly the keys `records` and `total`.
  - `records`: an array, in ascending start order, of one object per valid slot, each with exactly the keys `start` and `end`, holding that slot's start and end minutes.
  - `total`: the number of valid slots.
- `answer.json` repeats the same records and total, and its `path` is the slots file's path, exactly as the user wrote it.

Every case of this task can be answered; do not decline.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "path": "<the path of the file you wrote besides answer.json, relative to your working directory, such as reports/x.json (never absolute)>",
  "records": [
    {
      "start": <a whole number: inclusive slot start minute>,
      "end": <a whole number: exclusive slot end minute>
    }
  ],
  "total": <a whole number: number of available grid-aligned slots>
}
```

Its fields:

- `path` (text): The slots file's path, as the user wrote it
- `records` (list): Complete ordered task results
  - `start` (whole number): Inclusive slot start minute
  - `end` (whole number): Exclusive slot end minute
- `total` (whole number): Number of available grid-aligned slots
