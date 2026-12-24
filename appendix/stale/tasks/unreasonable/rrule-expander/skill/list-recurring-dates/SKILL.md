---
name: list-recurring-dates
description: List the occurrences of a daily recurring calendar event (an .ics invite with an RRULE) that fall within the dates someone asks about.
---

# Listing a recurring event's occurrences

Someone sends a calendar invite (`.ics`) of a repeating event and asks when it happens over some days. List every occurrence in those days.

## Reading the invite

In the `VEVENT`, the first occurrence is `DTSTART` (e.g. `DTSTART:20250818T071500`, 18 August 2025 at 07:15, local time) and the repetition is `RRULE`, e.g. `RRULE:FREQ=DAILY;INTERVAL=4;COUNT=8`. A long line may be folded onto the next one, which then starts with a space.

The rules handled here are `FREQ=DAILY` with:

- `INTERVAL=n`: every n days (1 when absent). Occurrences keep DTSTART's time of day, and the days are counted on the calendar, leap days included.
- `COUNT=n`: the series has n occurrences in all, **counted from DTSTART**, so occurrences before the days asked about still use up the count.
- `UNTIL=<date-time>`: no occurrence after it; an occurrence exactly at UNTIL is included.
- Neither COUNT nor UNTIL: the series never ends.

DTSTART itself is the first occurrence.

## The days asked about

"Between March 9 and March 20", "in March", "the week of April 13 to 19": both the first and the last day count whole, from 00:00:00 on the first day to 23:59:59 on the last. List every occurrence in that span, earliest first.

## Output format

Explain briefly, then end the reply with `<answer>`, one occurrence per line as `YYYY-MM-DD HH:MM` in the invite's local time, earliest first, and `</answer>`, each on a line of its own. If none falls in those days, the only line is `none`. For example:

```
<answer>
2025-08-22 07:15
2025-08-26 07:15
</answer>
```
