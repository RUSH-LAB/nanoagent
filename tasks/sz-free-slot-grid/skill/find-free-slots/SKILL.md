---
name: find-free-slots
description: List every meeting slot on a fixed start-time grid that fits in someone's free window and clashes with nothing on their calendar.
---

# Finding free slots

The person says when their window opens and closes, how long the meeting is, how often a meeting may start, and
what is already on their calendar. List every slot they could book.

When the person gives calendar exports, use the supplied date and combine the events from all calendars
they need to be free. The CSVs carry `Subject`, `Start Date`, `Start Time`, `End Date`, `End Time`,
and `Show As`. Dates are year-month-day and times are local 24-hour times in the same time zone. Blank times
on an all-day entry mean midnight at the start of the date in each column. Ignore entries marked Free.
Busy, Tentative and Out of Office all block time. Use the actual start and end dates before clipping an
event to the date being scheduled, so an overnight event still blocks the part on that date.

## Rules

- Work in minutes of the day, with clock times read as the person means them (2 in an afternoon schedule is 14:00).
- Start times run from the window's opening in whole steps: opening, opening plus one step, and so on. The grid
  counts from the opening the person gives, not from the hour.
- A slot runs from its start for the meeting's length and must end no later than the window closes.
- Every interval includes its start and excludes its end, so a slot may begin the minute an event ends or end the
  minute one begins. A calendar entry with no length blocks nothing.
- A slot is open when it overlaps no calendar entry, including entries that begin before the window or run past it.
- Work it out with code over every grid start; do not eyeball it.

## Output format

Explain briefly, then end your reply with `<answer>` on a line of its own, one line per open slot in start order as
`HH:MM-HH:MM` on a 24-hour clock, then `Total: ` and the number of slots, then `</answer>` on a line of its own. With
no open slot, the block holds only `Total: 0`.

```
<answer>
09:30-10:15
14:00-14:45
Total: 2
</answer>
```
