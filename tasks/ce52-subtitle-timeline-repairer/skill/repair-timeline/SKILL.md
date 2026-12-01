---
name: repair-timeline
description: Repairs subtitle timings by shifting, clipping, enforcing gaps, and dropping invalid cues. Use it when asked to repair a subtitle fixture.
---

# Repair timeline

## Job
Repair a subtitle timeline by applying an integer shift to every cue, clipping to the video duration, enforcing a minimum gap after the last retained cue, and keeping only cues whose final start time is strictly before their final end time.

## Input
The message gives you:
- a run token: a fixed 32-hex string used in output paths;
- a task input: a fixture name, an integer offset in milliseconds, a video duration in milliseconds, and a minimum gap in milliseconds;
- original cues in processing order, each with an id, a start time, an end time, and text.

Use the task input, ids, and text exactly as given. You can use a shell, Python, or any available tool for the arithmetic; no other data is needed.

## Processing
All times are whole milliseconds; use integer arithmetic and do not round.

For each cue in original order:
1. Add the offset to the cue's start and end times.
2. Clamp both times to the range from 0 through the video duration.
3. If a previous cue has been retained, raise the start time when necessary so it is at least the previous retained cue's end time plus the minimum gap. Do not clamp the start again after this raise.
4. After clamping, never move an end time forward; only a start time may be delayed.
5. Keep the cue exactly when its final start time is strictly less than its final end time; otherwise drop it.
6. A dropped cue does not update the previous retained end time. The first retained cue has no leading gap.

Preserve the original order in both the retained list and the dropped-id list. Do not sort. Use an empty list when there are no entries.

## Files to write
Before returning, write two files under a `reports` directory. If the run token is `<run>`, the paths are:
- `reports/<run>.read.json`
- `reports/<run>.json`

Use the run token exactly as given.

The `.read.json` file is a JSON object with these keys:
- `run`: the run token
- `task`: the exact task input
- `originals`: the original cue list, in order; each object has `id`, `start_ms`, `end_ms`, and `text`
- `candidates`: one entry per original cue, in the same order; each object has `id` and `text` copied from the original and `start_ms` and `end_ms` set to the computed candidate times after all the rules above.

The `.json` file is a JSON object with these keys:
- `run`: the run token
- `task`: the exact task input
- `subtitles`: the retained cues, in original order; each object has `id`, `start_ms`, `end_ms`, and `text`
- `dropped_ids`: the dropped cue ids, in original order.

The `task` object in both files has `case_id`, `offset_ms`, `duration_ms`, and `gap_ms`, copied exactly from the input. Use `[]` for empty lists.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value.

```json
{
  "run": "<string>",
  "task": {
    "case_id": "<one of tutorial, overlap, edges, empty>",
    "offset_ms": "<a whole number, not text: integer shift, from -60000 to 60000 milliseconds>",
    "duration_ms": "<a whole number, not text: video duration, from 1 to 120000 milliseconds>",
    "gap_ms": "<a whole number, not text: minimum gap between retained cues, from 0 to 5000 milliseconds>"
  },
  "subtitles": [
    {
      "id": "<original unique cue ID>",
      "start_ms": "<a whole number, not text: start in integer milliseconds>",
      "end_ms": "<a whole number, not text: end in integer milliseconds>",
      "text": "<exact original subtitle text>"
    }
  ],
  "dropped_ids": [
    "<string>"
  ]
}
```

Its fields:

- `run` (text)
- `task` (object): Exact task input
  - `case_id` (one of `tutorial`, `overlap`, `edges`, `empty`): Fixture
  - `offset_ms` (whole number): Integer shift, from -60000 to 60000 milliseconds
  - `duration_ms` (whole number): Video duration, from 1 to 120000 milliseconds
  - `gap_ms` (whole number): Minimum gap between retained cues, from 0 to 5000 milliseconds
- `subtitles` (list): Retained subtitle records saved to this run's file
  - `id` (text): Original unique cue ID
  - `start_ms` (whole number): Start in integer milliseconds
  - `end_ms` (whole number): End in integer milliseconds
  - `text` (text): Exact original subtitle text
- `dropped_ids` (list): Dropped cue IDs, in original order
