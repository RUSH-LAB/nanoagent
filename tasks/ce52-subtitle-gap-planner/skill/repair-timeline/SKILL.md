---
name: repair-timeline
description: Repairs shifted subtitle cue timings by enforcing minimum-gap and overlap rules, then writes the two required JSON report files. Use when asked to repair subtitle fixture timing.
---

# Repair timeline

## Job

Repair subtitle cues after their times have already been shifted by an integer offset and clipped to a video duration. Apply the minimum-gap rule to decide which cues can be kept, record adjusted starts, and write the two required JSON report files.

## Input values

Use exact whole-number milliseconds. Do not round, do not re-shift, do not re-clip, and do not alter any text or id.

Choose a run token of your own: 32 lowercase hexadecimal characters (0-9, a-f). Use it as the `run` value and to form the report file names, the same token everywhere.

The task input object has these keys:
- `case_id`: one of `tutorial`, `overlap`, `edges`, `empty`
- `offset_ms`: whole number, the shift that was already applied
- `duration_ms`: whole number, the video duration
- `gap_ms`: whole number, the minimum gap

Each cue record has these keys:
- `id`
- `start_ms`
- `end_ms`
- `text`

Candidates are already shifted and clipped; they have not been adjusted for overlaps or the gap.

## Repair rule

Process candidates in the exact order given; never sort them.

Keep `previous_end` only from retained cues. Before any cue has been retained, `previous_end` is unset.

For each candidate:

1. Read its `start_ms` and `end_ms`.
2. If `previous_end` is set, adjusted start = max(candidate start, `previous_end` + `gap_ms`).
3. If no previous cue has been retained, adjusted start = candidate start. There is no leading gap requirement.
4. Leave `end_ms` unchanged and do not clip the adjusted start again.
5. Retain the cue only if adjusted start < candidate end.
6. If retained, record `id`, adjusted start, unchanged end, and exact text, then set `previous_end` to the candidate's unchanged end.
7. If not retained, record its `id` in the dropped list and leave `previous_end` unchanged.

Use `[]` when a list is empty. Preserve the original processing order in both the retained list and the dropped id list.

## Report files

Write two JSON files in the `reports` directory:

- `reports/<run>.read.json`
- `reports/<run>.json`

where `<run>` is your run token.

The read file is a JSON object with exactly these keys:
- `run`: the run token
- `task`: the exact task input object, containing `case_id`, `offset_ms`, `duration_ms`, and `gap_ms`
- `originals`: the original cue records, each with `id`, `start_ms`, `end_ms`, and `text`
- `candidates`: the shifted/clipped candidate records, each with `id`, `start_ms`, `end_ms`, and `text`

The run's JSON file is a JSON object with exactly these keys:
- `run`: the run token
- `task`: the exact task input object
- `subtitles`: retained cue records, each with `id`, adjusted `start_ms`, unchanged `end_ms`, and exact `text`
- `dropped_ids`: dropped cue ids in original order

Write both files before finishing; the verifier reads them.

## Reference data

The task's own data, the same for every case; use these values exactly:

`overlap.json`:

```
[
  {
    "id": "a",
    "start_ms": 0,
    "end_ms": 900,
    "text": "Open the door."
  },
  {
    "id": "b",
    "start_ms": 400,
    "end_ms": 800,
    "text": "Too brief."
  },
  {
    "id": "c",
    "start_ms": 700,
    "end_ms": 1800,
    "text": "We made it."
  },
  {
    "id": "d",
    "start_ms": 1800,
    "end_ms": 1900,
    "text": "Wait."
  },
  {
    "id": "e",
    "start_ms": 2100,
    "end_ms": 3100,
    "text": "Keep going."
  },
  {
    "id": "f",
    "start_ms": 3000,
    "end_ms": 4500,
    "text": "The end."
  }
]
```

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "run": "<your run token: 32 lowercase hex characters>",
  "task": {
    "case_id": "<one of tutorial, overlap, edges, empty>",
    "offset_ms": <a whole number: integer shift, from -60000 to 60000 milliseconds>,
    "duration_ms": <a whole number: video duration, from 1 to 120000 milliseconds>,
    "gap_ms": <a whole number: minimum gap between retained cues, from 0 to 5000 milliseconds>
  },
  "subtitles": [
    {
      "id": "<original unique cue ID>",
      "start_ms": <a whole number: start in integer milliseconds>,
      "end_ms": <a whole number: end in integer milliseconds>,
      "text": "<exact original subtitle text>"
    }
  ],
  "dropped_ids": [
    "<string>"
  ]
}
```

Its fields:

- `run` (text): Your run token, 32 lowercase hex characters, the same as in the report file names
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
