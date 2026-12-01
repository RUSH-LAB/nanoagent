---
name: earliest-common-slot
description: Finds the earliest common free slot for a group within a working day. Use it when asked to schedule a meeting everyone can attend.
---

# Earliest common slot

## Task

Find the earliest time on one of the requested days when every person is free for the required meeting duration, entirely inside the working day.

## Input and assumptions

- The given busy times are complete for the week; there is no other calendar to consider.
- A time is available only when every person is free. If any person is busy, that time is not available for the group.
- Busy intervals and meetings are half-open: an interval that ends at a boundary leaves that boundary free, and an interval that starts at that boundary does not overlap it. Two intervals that merely touch do not conflict.
- The working day is bounded by the given working-day start and end times. The meeting must lie entirely inside those bounds.
- Only the requested days are possible. Their order in the input is irrelevant.

## Compute free gaps

- Merge all busy intervals that overlap or touch, including intervals belonging to different people, into continuous busy spans.
- Free gaps are the remaining time inside the working day on requested days: from the working-day start to the first busy span, between busy spans, and from the last busy span to the working-day end.

## Choose the earliest slot

- Consider requested days in week order: Monday, Tuesday, Wednesday, Thursday, Friday, Saturday, Sunday.
- Within a day, consider free gaps in order of their start time.
- Pick the start of the first free gap whose length is at least the required meeting duration.
- The meeting ends at that start plus the required duration, measured in minutes. It need not fill the rest of the gap.
- If no requested day has a free gap long enough, the result's day, start, and end must all be null.

## Conventions

- Write times as HH:MM, with leading zeros where needed.
- Durations are in minutes; the end time is simply the start time plus the duration, with no rounding.
- Use week order even if the input lists days in another order.
- You may use a shell, Python, or any other available tool to help compute the answer.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "day": "<one of mon, tue, wed, thu, fri, sat, sun, or null>",
  "start": <text or null: its start, HH:MM>,
  "end": <text or null: its end, start plus the duration, HH:MM>
}
```

Its fields:

- `day` (one of `mon`, `tue`, `wed`, `thu`, `fri`, `sat`, `sun` or null): The earliest slot's day, or null when no gap is long enough
- `start` (text or null): Its start, HH:MM, or null
- `end` (text or null): Its end, start plus the duration, HH:MM, or null
