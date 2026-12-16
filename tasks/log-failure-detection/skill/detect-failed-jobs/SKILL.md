---
name: detect-failed-jobs
description: Work out each scheduled job's final status from the scheduler's merged event log and list the jobs that need attention.
---

# Which jobs need attention

The person names the jobs that should have run, or gives the crontab that starts them, and gives the scheduler's log. Each event line reads `<timestamp> seq=<n> job=<job id> <EVENT>`, with EVENT one of `QUEUED`, `START`, `ERROR`, `SUCCESS` and the timestamp in UTC, like `2031-05-17T06:07:08Z`; other lines (worker notes, heartbeats) carry no event, even when they quote one. A note that quotes an event starts with a timestamp of its own and then its writer, `scheduler:` or a worker, where an event line has its `seq=`. The log is merged from several workers, so its lines are not in time order.

## Which jobs

The jobs are those the person names, in that order. If they give the crontab instead, the jobs are those it starts on the date they ask about, in the order of its lines. Only read it, never run its commands.

- A line holds minute, hour, day of the month, month, weekday (`0` is Sunday, `6` is Saturday) and the command; its times are UTC. A field is `*` for any value, or numbers and ranges separated by commas, such as `1,15` or `1-5`. A job is due on a date when the day of the month, the month and the weekday all fit.
- `run-job <job id>` starts that job; other commands start none. A line that begins with `#` is switched off.
- The date only decides which jobs were due. Each one's status comes from its whole run in the log, including events after midnight: a job that starts late that day and ends the next day has ended.

## Which events

- Exports of the same log can overlap. A line that stands in more than one, with the same timestamp, `seq`, job and event, is one event; lines that differ in any of these are different events.
- There can be one log per machine. Merge them; each counts its own `seq`, so `seq` only compares events of the same log.
- If the person says a machine's clock was wrong, first correct every time in that machine's log, and only there. A clock that ran fast wrote times that are too late.
- If the person asks how things stood at a moment, turn it into UTC, with the offset in force there on that date, and use only the events up to and including it. A time given to the minute means its first second. A job first queued later is `missing`.

## Final status

- For each job, take all its events and order them by timestamp; two events with the same timestamp are ordered by `seq`, the larger one later. `seq` only settles such ties: numbers can repeat, and two events that share one are still two events. Never use the order the lines appear in the file.
- The latest event decides the status: `QUEUED` is `queued`, `START` is `running`, `ERROR` is `failed`, `SUCCESS` is `succeeded`.
- A job with no events at all is `missing`.

## Needs attention

A job needs attention when its final status is `failed`, `running` (it started and never finished) or `missing` (it never ran). A job still `queued` or `succeeded` does not.

## Output format

Explain briefly what happened, then end the reply with the answer between `<answer>` and `</answer>`, each on a line of its own: one line per job, in the order the person named them or the crontab lists them, as `<job id>: <status>`, then a last line `Needs attention:` with those jobs in that order, separated by `, `, or `none`. If the person asks how many tries the jobs took, each job's line also gives its number of `START` events, as `<job id>: <status>, <n> tries`, with `1 try` for one and `0 tries` for none.

```
<answer>
wind-tower-clock: failed
feed-goldfish: queued
water-ferns: missing
Needs attention: wind-tower-clock, water-ferns
</answer>
```
