---
name: detect-failed-jobs
description: Work out each scheduled job's final status from the scheduler's merged event log and list the jobs that need attention.
---

# Which jobs need attention

The person gives the jobs that should have run (`jobs.txt`, one job id per line) and the scheduler's log (`scheduler.log`). Each event line reads `<timestamp> seq=<n> job=<job id> <EVENT>`, with EVENT one of `QUEUED`, `START`, `ERROR`, `SUCCESS`; other lines (worker notes, heartbeats) carry no event. The log is merged from several workers, so its lines are not in time order.

## Final status

- For each job in `jobs.txt`, take all its events and order them by timestamp; two events with the same timestamp are ordered by `seq`, the larger one later. Never use the order the lines appear in the file.
- The latest event decides the status: `QUEUED` is `queued`, `START` is `running`, `ERROR` is `failed`, `SUCCESS` is `succeeded`.
- A job with no events at all is `missing`.

## Needs attention

A job needs attention when its final status is `failed`, `running` (it started and never finished) or `missing` (it never ran). A job still `queued` or `succeeded` does not.

## Output format

Explain briefly what happened, then end the reply with the answer between `<answer>` and `</answer>`, each on a line of its own: one line per job, in the order of `jobs.txt`, as `<job id>: <status>`, then a last line `Needs attention:` with those jobs in the order of `jobs.txt`, separated by `, `, or `none`.

```
<answer>
etl-orders: succeeded
etl-customers: failed
export-finance: queued
Needs attention: etl-customers
</answer>
```
