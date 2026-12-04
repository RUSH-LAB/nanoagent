---
name: expand-rrule
description: List the occurrences of a daily calendar recurrence rule (RFC 5545 RRULE with INTERVAL, COUNT or UNTIL) that fall inside a date-time window.
---

# Expand a daily recurrence

The event starts at DTSTART, a date-time in basic format `YYYYMMDDTHHMMSS`, or `YYYYMMDDTHHMMSSZ` in UTC. The rule is `FREQ=DAILY`, maybe with `INTERVAL`, and with `COUNT` or `UNTIL` (never both); no other parts.

## Rules

1. The occurrences are DTSTART, then every INTERVAL days after it (INTERVAL 1 when not given), all at DTSTART's time of day.
2. `COUNT=n`: the series has n occurrences in all, counted from DTSTART, whether or not they fall in the window.
3. `UNTIL=t`: the series stops at t; an occurrence exactly at t is included, one later than t (even on the same day) is not.
4. Keep only the occurrences inside the window, both ends included.
5. If the person asks for only the first N, keep the first N of those.

## The result

Save `occurrences.txt` in the working folder: one occurrence per line, earliest first, in the same basic format as DTSTART (with the `Z` when DTSTART has it), nothing else. If none fall in the window, the file is empty.
