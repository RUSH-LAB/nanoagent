---
name: schedule-jobs
description: Computes earliest start and finish times for an acyclic job graph with unlimited parallel workers. Use it when asked to schedule jobs from their prerequisites and durations.
---

# Schedule jobs

## Input

- You are given a list of jobs. Each job has a unique identifier, a nonnegative duration, and a list of direct prerequisites.
- The prerequisites form an acyclic graph: no job depends on itself, directly or through a chain, and every prerequisite refers to a different existing job.
- The graph is fully described by the given data; no external data is needed.

## Computing Times

- A job's start time is 0 if it has no prerequisites; otherwise it is the maximum finish time among all of its direct prerequisites.
- A job's finish time equals its start time plus its duration.
- Use integer arithmetic; all times are whole numbers.
- Zero-duration jobs finish at the same instant they start, so chains of them add no elapsed time.
- The total completion time is the maximum finish time over all jobs, or 0 if there are no jobs.

## Saving the Result

- Write the schedule as a new UTF-8 JSON file at the path the user gives, creating its folder if needed; never overwrite an existing file there.
- The file holds an object with exactly two keys:
  - `records`: an array of objects, one per job, sorted in ascending order by `job_id`, each with exactly the keys `job_id`, `start` and `finish` (whole numbers).
  - `total`: the total completion time (a whole number).
- `answer.json` repeats the same records and total, and its `path` is the schedule file's path, exactly as the user wrote it.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "path": "<the path of the file you wrote besides answer.json, relative to your working directory, such as reports/x.json (never absolute)>",
  "records": [
    {
      "job_id": "<job identifier>",
      "start": <a whole number: earliest feasible start time>,
      "finish": <a whole number: start plus duration>
    }
  ],
  "total": <a whole number: earliest completion time of the whole dependency graph>
}
```

Its fields:

- `path` (text): The schedule file's path, as the user wrote it
- `records` (list): Complete ordered task results
  - `job_id` (text): Job identifier
  - `start` (whole number): Earliest feasible start time
  - `finish` (whole number): Start plus duration
- `total` (whole number): Earliest completion time of the whole dependency graph
