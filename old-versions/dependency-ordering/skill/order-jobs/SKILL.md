---
name: order-jobs
description: Topologically orders a plan's dependent jobs or finds a dependency cycle, and saves the result as a report named by its SHA-256 digest. Use when asked to order jobs by prerequisites.
---

# Order jobs

## Job

You are given a plan's name and its jobs, each with the jobs that must be done before it. Put the jobs in an order where every prerequisite comes before the job that needs it, or find that no such order exists because the dependencies form a cycle. Save the result as a report file and describe that file in `answer.json`. You may use a shell or Python.

## Rules

- If the jobs can be ordered, the status is `ordered` and the order lists every job exactly once, each one after all of its prerequisites. Any such order is correct; add no job that the plan does not have.
- If the dependencies contain a directed cycle, the status is `cycle` and the order is empty.
- A plan with no jobs is `ordered` with an empty order.
- Job names are case-sensitive: write them exactly as given.

## The report file

1. Write a JSON object with exactly the keys `plan` (the plan's name), `status` (`ordered` or `cycle`) and `order` (the list of job names). A compact form with sorted keys and a final newline works well, but any valid JSON is fine.
2. The digest is the SHA-256 of the report's exact bytes, as 64 lowercase hexadecimal characters.
3. Save the report at `reports/result-<digest>.json` in your working directory (the folder you were started in). Compute the digest from the bytes you actually save, and do not change the file afterwards.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "plan": "<the plan's name>",
  "path": "<the path of the file you wrote besides answer.json, relative to your working directory, such as reports/x.json (never absolute)>",
  "digest": "<the report's SHA-256, 64 lowercase hex characters>",
  "count": <a whole number: the number of jobs in the report's order>
}
```

Its fields:

- `plan` (text): The plan's name, the same as in the report
- `path` (text): The report's path, `reports/result-<digest>.json`
- `digest` (text): The SHA-256 of the report file's bytes
- `count` (whole number): How many jobs the report's order lists (0 for a cycle)
