---
name: data-vintage
description: Rebuild economic data exactly as it stood at a past moment from a release log of every release and revision, for backtesting forecasts without look-ahead.
---

# Data as of a cutoff

The person has a release log, one row per release of a data series: `release_id`, `series`, `period` (a month,
`YYYY-MM`), `value` (a whole number), `published_utc` (an ISO timestamp in UTC) and `revision`. They give a cutoff
moment and the series they want, and ask which value was current for each month at the cutoff.

## Rules

- Turn the cutoff into UTC first. A local time (New York, London, ...) is converted with the daylight saving rule in
  force on that date.
- A release counts only when it was published at or before the cutoff (a release stamped exactly at the cutoff
  counts) and its period is not after the cutoff's month in UTC. A release for a later month, even one already
  published, is left out.
- Keep only the series asked for, matching the log's series names.
- For each series and month, the current release is the one with the latest publication time; among those published
  at the same moment, the highest revision; if that still ties, the greatest release id compared as text, character
  by character (so `TR-9` beats `TR-12`). A revision number never beats a later publication time.
- A value of zero is a real reading. A series and month with no counting release is left out.
- Work it out with code over the whole log.

## Output format

Explain briefly, then end your reply with `<answer>` on a line of its own, one line per series and month as
`<series> <period> <release id> <value>`, sorted by series name and then period, then `</answer>` on a line of its
own. With nothing current, the block holds only `none`.

```
<answer>
gdp 2026-03 G-17 5120
gdp 2026-04 G-21 5134
</answer>
```
