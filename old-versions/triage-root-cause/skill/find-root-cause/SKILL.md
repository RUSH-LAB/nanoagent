---
name: find-root-cause
description: Finds the root-cause service in a dependency graph from alert timestamps and blast radius. Use when asked to explain an outage by its alerts.
---

# Find root cause

## Goal
Identify the alerting service whose failure best explains the outage: the candidate root with the largest blast radius.

## Input and files
You will receive the case data as plain English in the message: every service, the services it directly depends on, and whether it alerts, with its alert timestamp. Write the outage to the file path the message gives (of the form `outages/outage-<seed>-<services>.json`). You may use a shell, Python, or any other available tool to compute the answer; nothing else is provided.

## Outage file shape
The JSON file has one top-level key, `services`. Its value is an object with one key per service in the case, every service listed, alerting or not, named exactly as given. Each service's value is an object with exactly two keys:
- `alert`: the alert time exactly as given, a UTC timestamp string of the form `YYYY-MM-DDTHH:MM:SSZ`, or `null` when that service is not alerting.
- `depends_on`: a list of the service names this service directly depends on, sorted A to Z, or an empty list when it has none.

## Algorithm
1. Build the dependency graph from the `services` object: follow `depends_on` for direct edges and read alert status from `alert`.
2. Consider only services whose `alert` is not `null` as alerting services.
3. For each alerting service, compute all services reachable by following `depends_on` edges (transitive dependencies). A candidate root is an alerting service with no alerting service among those transitive dependencies.
4. For each candidate root, compute all alerting services that have the candidate among their transitive dependencies. The blast radius is the number of those alerting services, not counting the candidate itself.
5. Pick the root cause as the candidate with the largest blast radius. If tied, pick the one with the chronologically earliest alert; if still tied, pick the one whose service name is lexicographically smallest. The earliest alert overall is not necessarily the root cause.
6. Every other candidate root is an other candidate; sort those names lexicographically. If there are none, that list is empty.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "file": "<the path of the file you wrote besides answer.json, relative to your working directory, such as reports/x.json (never absolute)>",
  "root_cause": "<the candidate root with the largest blast radius, ties to the earlier alert, then the name>",
  "blast_radius": <a whole number: how many alerting services transitively depend on the root cause, not counting the root cause itself>,
  "other_candidates": [
    "<string>"
  ]
}
```

Its fields:

- `file` (text): The outage generated for the seed and service count, outages/outage-<seed>-<services>.json
- `root_cause` (text): The candidate root with the largest blast radius, ties to the earlier alert, then the name
- `blast_radius` (whole number): How many alerting services transitively depend on the root cause, not counting the root cause itself
- `other_candidates` (list): Every other candidate root (an alerting service with no alerting transitive dependency), sorted
