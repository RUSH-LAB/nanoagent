---
name: detect-failed-jobs
description: Classifies each job by its latest event and reports the ones needing attention. Use it when asked to list failed, running, or missing jobs.
---

# Detect failed jobs

## Goal
Classify every registered job by its latest event, save a report of the jobs that need attention, and describe the saved report in `answer.json`.

## Input
The prompt is the only source. It gives the batch name, the registered jobs in their registration order, and each job's events. Every event has a kind (QUEUED, START, ERROR or SUCCESS), a timestamp and a sequence number. Do not use any other source.

## Final status rules
For each registered job:
- Gather all events for that job.
- Sort them by timestamp. If two events have the same timestamp, the one with the larger sequence number is later. Do not use the order the events are listed in.
- The final status is decided by the last event in that sorted order:
  - QUEUED -> `queued`
  - START -> `running`
  - ERROR -> `failed`
  - SUCCESS -> `succeeded`
- If a registered job has no events, its final status is `missing`.

## Report contents
The report is one JSON object with exactly these keys:
- `batch`: the batch name from the prompt.
- `statuses`: one object per registered job, in registration order. Each object has exactly the keys `job_id` (the job ID) and `status` (one of `succeeded`, `failed`, `running`, `queued` or `missing`).
- `failed`: the IDs of all and only the jobs whose final status is `failed`, `running` or `missing`, in registration order. Jobs that are `queued` or `succeeded` are not failures.

## Report bytes and file name
- Serialize the report object exactly as Python's `json.dumps(report, sort_keys=True, ensure_ascii=False, separators=(',', ':'))` does, then append exactly one newline. Encode it as UTF-8. These are the report's bytes.
- The digest is the SHA-256 of those bytes, as 64 lowercase hexadecimal digits.
- Write the bytes, unchanged, to `reports/result-<digest>.json` in your working directory (the folder you were started in), creating the `reports` directory if needed.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "batch": "<the batch name>",
  "path": "<the path of the file you wrote besides answer.json, relative to your working directory, such as reports/x.json (never absolute)>",
  "digest": "<the report's SHA-256, 64 lowercase hex digits>",
  "count": <a whole number: how many status entries the report has>
}
```

Its fields:

- `batch` (text): the batch name
- `path` (text): the report's path relative to your working directory
- `digest` (text): the SHA-256 of the report's bytes
- `count` (whole number): the number of entries in the report's `statuses`
