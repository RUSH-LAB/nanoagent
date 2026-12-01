---
name: find-error-hotspot
description: Finds the route with the most 5xx responses in an access log and whether it took at least 10% of traffic. Use when asked which route is behind an incident's 5xx errors.
---

# Find error hotspot

## Goal

Find the requested route that served the most 5xx responses in the access log, and decide whether that same route also received at least 10% of all requests.

## What you are given

The message names an access log in your working folder, generated for a seed and request count. It is a CSV file with a header row; each following row is one request. For each row, read the requested route (the `endpoint` column) and the HTTP status code (the `status` column). Use the route exactly as it appears; do not merge or normalize route strings that differ as text.

## Counting rules

- A 5xx response is any status code starting with the digit 5, so 500 through 599.
- Count each row once.
- Count 5xx responses per route using only rows with a 5xx status.
- Count all requests per route using every row, regardless of status.
- Total requests is the number of rows in the log.
- Total 5xx responses is the number of rows with a 5xx status.

## Choosing the route

- Compare the per-route 5xx counts.
- Pick the route with the largest 5xx count.
- If two or more routes tie for the largest count, pick the one that comes first in lexicographic order of the exact route string.

## 10% check

- For the chosen route, use its count across all rows.
- The overall result is true exactly when that count is at least 10% of total requests.
- Use integer arithmetic for the comparison: `route_all_requests * 10 >= total_requests`.
- Do not round either side before comparing.

## What to compute

- Total 5xx responses is a whole number: every 5xx row in the log.
- The chosen route's 5xx count is its exact count of 5xx rows, a whole number. Report the exact count, not an approximate or streaming estimate.
- The overall check is the result of the 10% comparison above.
- The log's path is written exactly as the message gives it, relative to your working directory.

## Computation method

Use any tools you have, such as a shell or Python, to read the log and count rows. Exact counting from the log gives the values needed.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "file": "<the access log generated for the seed and request count, traffic/traffic-<seed>-<requests>.csv>",
  "endpoint": "<the endpoint that served the most 5xx responses>",
  "error_requests": <a whole number: how many requests in the log got a 5xx response>,
  "endpoint_errors_estimate": <a whole number: the exact count of 5xx responses the endpoint served>,
  "heavy_overall": <true or false: whether the endpoint received at least 10% of all requests, whatever their status>
}
```

Its fields:

- `file` (text): The access log generated for the seed and request count, traffic/traffic-<seed>-<requests>.csv
- `endpoint` (text): The endpoint that served the most 5xx responses
- `error_requests` (whole number): How many requests in the log got a 5xx response
- `endpoint_errors_estimate` (whole number): The exact count of 5xx responses the endpoint served
- `heavy_overall` (true or false): Whether the endpoint received at least 10% of all requests, whatever their status
