---
name: reconcile-schedule
description: Processes schedule-change announcements, reconstructs the final conference timetable, and reports remaining overlaps. Use it when asked to apply corrections and list conflicts.
---

# Reconcile schedule

## What you are given
You receive the initial conference schedule and a series of message sentences. Each event has an identifier, a title, a room, a list of speaker identifiers, and a start and end time with an explicit UTC offset.

## Processing the messages
Work through the messages in the exact order they are listed. Do not reorder or sort the messages. Identifiers are case-sensitive.

Each message is exactly one:
- Cancel \<event identifier\>
- Reinstate \<event identifier\>
- Move \<event identifier\> to room \<room name\>
- Swap rooms of \<event identifier\> and \<other identifier\>
- Reschedule \<event identifier\> to \<start\> through \<end\>

A message may begin with `Correction: `; apply the command in that position exactly as if the prefix were absent.

## Effect of each command
- Cancel marks that event as cancelled but keeps all its current details.
- Reinstate makes a previously cancelled event active again, using the details it has at that moment, including any changes made while it was cancelled.
- Move changes only that event's room.
- Swap rooms exchanges the rooms of the two named events; nothing else changes.
- Reschedule replaces both the start and end times; nothing else changes.

A cancelled event can still be moved, swapped, or rescheduled later. Reinstate uses the latest stored details. Do not invent changes. No command changes a title or a speaker list. Preserve all original titles, speaker lists, and identifier spellings.

## Times and UTC
Every supplied time has an explicit numeric offset. Convert each local time to UTC by applying that offset. Never infer a time zone or apply daylight-saving rules. Accept only offsets from -14:00 through +14:00, with no minus-zero offset, no omitted seconds, no leap seconds, and no fractional seconds. The end instant must be strictly after the start instant.

Report every UTC instant in the canonical text form `YYYY-MM-DDTHH:MM:SSZ`. Compare intervals and compute overlaps using the converted UTC instants.

## Conflicts
Only active events can conflict. Two active events conflict when:
- their intervals overlap, meaning the later of the two start instants is strictly before the earlier of the two end instants, and
- they share a room or have at least one speaker in common.

For each conflicting pair, note the common room when there is one; otherwise use the value meaning no common room. Note the shared speakers, remove duplicates, and sort them lexicographically by identifier. Compute the overlap interval: it starts at the later converted start time and ends at the earlier converted end time.

Report each pair once, with the two event identifiers sorted and the conflict pairs sorted by those identifier pairs.

You may use a shell, Python, or any other tool you have to perform these calculations. If the processed history leaves no active events, no cancelled events, or no conflicts, that is the correct outcome.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "events": [
    {
      "event_id": "<string>",
      "title": "<string>",
      "room": "<string>",
      "speakers": [
        "<string>"
      ],
      "start_utc": "<string>",
      "end_utc": "<string>"
    }
  ],
  "cancelled_event_ids": [
    "<string>"
  ],
  "conflicts": [
    {
      "event_ids": [
        "<string>"
      ],
      "room": <text or null: the common room, or null when only speakers conflict>,
      "shared_speakers": [
        "<string>"
      ],
      "overlap_start_utc": "<string>",
      "overlap_end_utc": "<string>"
    }
  ]
}
```

Its fields:

- `events` (list): All active events, sorted by event_id, with canonical UTC times
  - `event_id` (text)
  - `title` (text)
  - `room` (text)
  - `speakers` (list): Unique speaker IDs in lexicographic order
  - `start_utc` (text)
  - `end_utc` (text)
- `cancelled_event_ids` (list): All currently cancelled IDs in lexicographic order
- `conflicts` (list): Every remaining room or shared-speaker conflict, once per pair
  - `event_ids` (list): Exactly two different event IDs in lexicographic order
  - `room` (text or null): The common room, or null when only speakers conflict
  - `shared_speakers` (list)
  - `overlap_start_utc` (text)
  - `overlap_end_utc` (text)
