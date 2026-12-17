---
name: audit-cron-windows
description: Expand 5-field UTC cron job schedules over an audit window and report all non-exempt runs whose execution overlaps maintenance blackouts.
---

# Audit cron schedules against maintenance blackouts

Given a fixed UTC audit window `[audit_start, audit_end)`, a `jobs.json` schedule file, and a `blackouts.csv` maintenance calendar, count all evaluated job runs and list every run that overlaps at least one blackout window.

## Inputs

- `jobs.json` contains a `jobs` list where each item has `job_id`, `schedule` (5-field Vixie cron in UTC: `minute hour dom month dow`), `duration_minutes` (positive integer), `enabled` (boolean), and `allow_in_blackout` (boolean).
- `blackouts.csv` has columns `window_id`, `start_utc`, `end_utc`, and `reason` with UTC timestamps `YYYY-MM-DDTHH:MM:SSZ`. Ignore any blackout row where `end_utc <= start_utc`.

## Filtering and cron expansion

1. Skip any job with `enabled` set to `false` or `allow_in_blackout` set to `true`. Skipped jobs contribute neither to `Evaluated runs` nor to conflicts.
2. Evaluate every whole minute `t` (with `:00` seconds) strictly within the half-open audit window `audit_start <= t < audit_end`.
3. Standard 5-field Vixie cron matching in UTC:
   - `minute` (`0`–`59`), `hour` (`0`–`23`), `dom` (`1`–`31`), `month` (`1`–`12`), `dow` (`0`–`7`, where both `0` and `7` mean Sunday, `1` is Monday, ..., `6` is Saturday).
   - Each field is a comma-separated list of `*`, single integers `n`, inclusive ranges `a-b`, or stepped expressions `*/s`, `a-b/s`, or `a/s` (from `a` through the field maximum stepping by `s`).
   - **Day-of-month vs day-of-week rule**: a field is unrestricted only when the entire field is literally `*`. When **both** `dom` and `dow` are restricted, a date matches if **either** `dom` or `dow` matches (logical OR). When only one is restricted, that field must match.
4. `Evaluated runs` is the total number of `(job, fire_time)` runs across all enabled, non-exempt jobs with `audit_start <= fire_time < audit_end`.

## Blackout overlap

Each evaluated run occupies the half-open interval `[fire_time, fire_time + duration_minutes)`. It conflicts with a valid blackout window `[w_start, w_end)` if and only if the two half-open intervals intersect (`fire_time < w_end` and `w_start < fire_time + duration_minutes`). Touching only at an exact endpoint is **not** a conflict. Note that a run starting before `audit_end` can conflict with a blackout window whose start falls at or after `audit_end` if its duration spills into that blackout.

## Output format

Summarize briefly what you checked, then end your reply with `<answer>` on a line of its own, `Evaluated runs: <count>`, then either one line per conflicting run sorted chronologically by `fire_time` (and alphabetically by `job_id` for ties) in the form `<YYYY-MM-DDTHH:MM:SSZ> <job_id> <window_ids>` where `<window_ids>` are all overlapping blackout window IDs sorted alphabetically and joined with `;`, or `Conflicts: none` if there are no conflicts, then `</answer>` on a line of its own:

```
<answer>
Evaluated runs: 14
2026-04-03T02:00:00Z db-backup win-1
2026-04-03T02:30:00Z etl-sync win-1;win-2
</answer>
```
