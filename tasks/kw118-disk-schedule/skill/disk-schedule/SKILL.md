---
name: disk-schedule
description: Computes and saves a disk-scheduling result for FCFS, SSTF, or SCAN. Use it when asked to provide a verified schedule file.
---

# Disk schedule

## Job

You are given a disk-scheduling case. Compute the exact service order and total head movement, then write a JSON file named `result.json` in your working directory. Use your own tools, such as a shell or Python, as needed. Do not invent or guess values; compute the schedule exactly.

## Input

The input states:

- the number of cylinders; valid cylinder numbers are 0 through one less than that number;
- the initial head position;
- a list of requested cylinder numbers; each element is a separate request, duplicates are allowed, and each request has a zero-based original index;
- the policy: FCFS, SSTF, or SCAN;
- the direction: up or down; it is required but is ignored for FCFS and SSTF.

All requests are available at time 0, so arrival times do not affect the order.

## General rules

- The head-position history always begins with the initial head position.
- The request order is the list of original request indices in service order.
- The head-position history contains the initial head position, the cylinder of every serviced request, and, for SCAN, any physical endpoint visited at a direction reversal.
- Movement is the sum of the absolute differences between consecutive entries in the head-position history.
- Use exact integer arithmetic. Movement is a whole number; no rounding is applied.

## FCFS

- Serve the requests in original input order, i.e. choose the remaining request with the smallest original index.
- The head-position history is the initial head position followed by each serviced request's cylinder in that order.

## SSTF

- Set the current head to the initial head position.
- Repeatedly choose the remaining request that minimizes, in this comparison order: the absolute distance from the current head, then the request's cylinder, then the request's original index.
- Append that request's cylinder to the head-position history and make it the current head.
- Continue until all requests have been serviced.

## SCAN

- First serve all remaining requests whose cylinder equals the current head position, in original index order.
- If the direction is up, serve the remaining requests with cylinder greater than the current head in increasing cylinder order, breaking ties by original index. If the direction is down, serve the remaining requests with cylinder less than the current head in decreasing cylinder order, breaking ties by original index.
- When one direction's pass is complete, if any requests remain on the opposite side:
  - Append the physical endpoint to the head-position history: the highest valid cylinder for an up pass, or cylinder 0 for a down pass.
  - Reverse direction.
  - Serve the opposite-side requests: after reversing from up to down, use decreasing cylinder order; after reversing from down to up, use increasing cylinder order. Break ties by original index.
- Stop as soon as the last request has been serviced. If no opposite-side requests remain, do not append an endpoint.
- If the last serviced request is already at the physical endpoint and opposite-side requests remain, append the endpoint again before reversing; the endpoint value may therefore appear twice in the head-position history.

## Output file

Write `result.json` in your working directory. It must be a JSON object with exactly the keys `order`, `path`, and `movement`.

- `order`: an array of integers, the request indices in service order.
- `path`: an array of integers, the head-position history.
- `movement`: an integer, the total movement.

Do not add extra keys, and do not round, truncate, or reorder the computed values.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "path": "<the path of the file you wrote besides answer.json, relative to your working directory, such as reports/x.json (never absolute)>",
  "result": {
    "order": [
      <a whole number: integer>
    ],
    "path": [
      <a whole number: integer>
    ],
    "movement": <a whole number: movement>
  }
}
```

Its fields:

- `path` (text): the path of the result file you wrote, exactly `result.json`
- `result` (object): the same object you wrote to `result.json`
  - `order` (list): the request indices in service order
  - `path` (list): the head-position history
  - `movement` (whole number): the total head movement
