---
name: group-sessions
description: Partitions multi-user event streams into inactivity-gap sessions. Use it when asked to group events into sessions by time gaps.
---

# Group sessions

## Task

Given a set of events, each with a user, a whole-minute time, and an event identifier, partition each user's events into sessions. A session is a maximal chain of one user's events where each adjacent pair is separated by at most the given gap in minutes. Use only the supplied data; no external lookup is needed.

## Ordering events per user

- Treat each user separately.
- Ignore the order the events are listed in.
- For each user, sort events by minute ascending; if minutes tie, sort by event identifier as text ascending.
- Walk that sorted list in that order only.

## Session splitting

- Start the first session with that user's first event.
- Keep an event in the current session when its minute minus the previous event's minute is at most the gap.
- When the difference is more than the gap, close the current session and start a new session with the current event.
- Sessions are connected chains: only consecutive pairs decide splits, so a session may span more than the gap from its start to its end.
- A single-event session has its start and end equal to that event's minute.

## Session contents

- The start is the minute of the session's first event.
- The end is the minute of the session's last event, inclusive.
- The event identifiers are listed in the same sorted order used to build the session.
- All times are whole numbers; no rounding is needed.

## Sorting sessions

- Sort sessions by user identifier as text.
- Then sort by start minute ascending.
- If start minutes tie, sort by the session's first event identifier as text.
- The total is the number of sessions after sorting.

## Sessions file

- Write the sessions as a new UTF-8 JSON file at the path the user gives, creating its folder if needed; never overwrite an existing file there.
- The file holds an object with exactly the keys `records` and `total`.
- `records` is the sorted list of session objects, each with exactly the keys `user` (text), `start` and `end` (whole-number minutes) and `event_ids` (the session's event identifiers in its sorted order).
- `total` is the whole-number session count.
- `answer.json` repeats the same records and total, and its `path` is the sessions file's path, exactly as the user wrote it.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "path": "<the path of the file you wrote besides answer.json, relative to your working directory, such as reports/x.json (never absolute)>",
  "records": [
    {
      "user": "<session user identifier>",
      "start": <a whole number: first event time>,
      "end": <a whole number: last event time, inclusive>,
      "event_ids": [
        "<string>"
      ]
    }
  ],
  "total": <a whole number: number of sessions across all users>
}
```

Its fields:

- `path` (text): The sessions file's path, as the user wrote it
- `records` (list): Complete ordered task results
  - `user` (text): Session user identifier
  - `start` (whole number): First event time
  - `end` (whole number): Last event time, inclusive
  - `event_ids` (list): Events ordered by (minute, event_id)
- `total` (whole number): Number of sessions across all users
