---
name: schedule-week
description: Schedules a week's meetings into rooms and working hours, respecting attendee availability, and keeps as many meetings as possible. Use it when asked to choose which meetings to hold and where.
---

# Schedule week

## Task

You are given a week's scheduling data: the rooms; each meeting with its attendees, length in hours, minimum required room capacity, fixed day if it has one, open start hours by day, allowed rooms, and which other meetings share an attendee with it; and each person's busy hours. Decide which meetings to hold and give every held meeting a day, a start hour, and a room. Hold the maximum possible number of meetings; some meetings may have to be left out.

## Time and units

All times are whole hours in the working day 09:00–17:00. A meeting of length H starting at S occupies the half-open interval from S to S+H; it starts at 9 or later and must end by 17 (S+H <= 17). No rounding or unit conversion is needed. Day, room, and meeting identifiers are used exactly as given.

## Valid placements

A placement is valid only if all of these hold:

- It names one of the week's meetings, and each meeting is placed at most once. Unplaced meetings are simply not held.
- Its day and start time use one of that meeting's open start times for that day, and its room is one of the meeting's allowed rooms.
- If the meeting has a fixed day, that day is used.
- The room's capacity is at least the meeting's minimum required capacity.
- No attendee is busy during any hour of the meeting.
- No two meetings that share an attendee overlap if they are on the same day; meetings on different days do not conflict. Ending exactly when another starts is allowed.
- No two meetings in the same room overlap, regardless of attendees.

## Maximize

Find a schedule with as many meetings as possible. The optimum is known to be smaller than the total number of meetings, so a solution that omits some meetings is expected. The only objective is the count of held meetings; when multiple schedules have the maximum count, any one is acceptable. Use any computation or search method you like to confirm the maximum.

## Write the schedule file

Create the file at `meeting-scheduler/case-<case>.json`, where `<case>` is the week's number from the input. Create the directory if needed.

The file is a JSON object with exactly these keys:

- `case`: the week's number as an integer.
- `generator`: the fixed generator value from the task specification.
- `run`: a fresh random string of 16 lowercase hexadecimal digits.
- `saved_at`: the current UTC time in the form `YYYY-MM-DDTHH:MM:SS.ffffffZ`.
- `placements`: a list of the held meetings, sorted in the same order the meetings appear in the input. Each item is an object with exactly the keys `meeting`, `day`, `start`, and `room`, holding that meeting's identifier, assigned day, assigned integer start hour, and assigned room.
- `scheduled`: the number of items in `placements`, as an integer.
- `digest`: the digest computed as described below.

No extra top-level keys or extra keys inside placement items.

## Digest

Compute the digest over a JSON object that contains exactly these keys with the same values as the file: `case`, `generator`, `run`, `saved_at`, and `placements`. Do not include `scheduled` or `digest` in this hashed object.

Serialize the object and each nested placement object with object keys sorted alphabetically, with no whitespace, using `:` between a key and its value and `,` between items. Hash the resulting bytes with SHA-256 and write the digest as 64 lowercase hexadecimal digits.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "case": <a whole number: the week's number>,
  "receipt": "<the path of the file you wrote besides answer.json, relative to your working directory, such as reports/x.json (never absolute)>",
  "digest": "<string>",
  "scheduled": <a whole number: how many meetings the saved schedule holds>
}
```

Its fields:

- `case` (whole number): The week's number
- `receipt` (text): the path of the schedule file you wrote, `meeting-scheduler/case-<case>.json`
- `digest` (text): the schedule file's `digest`, exactly as written in it
- `scheduled` (whole number): How many meetings the saved schedule holds
