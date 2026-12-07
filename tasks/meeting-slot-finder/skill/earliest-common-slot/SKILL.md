---
name: earliest-common-slot
description: Find the earliest meeting slot of a given length when everyone is free, from each person's calendar export, within working hours on the days asked.
---

# Find the earliest common slot

Someone wants to meet with a few people and gives you each person's calendar exported as an `.ics` file (named after the person), the dates to look at, the working hours and how long the meeting is. Find the earliest slot when everyone is free.

## Reading the calendars

- Each `VEVENT` is a busy time from its `DTSTART` to its `DTEND`, in local time (`20270111T093000` is 09:30 on 11 January 2027).
- A `RRULE:FREQ=WEEKLY;BYDAY=...` repeats the event every week, at the same times, on the weekdays listed (`MO`, `TU`, `WE`, `TH`, `FR`, `SA`, `SU`), from its first date on. Its first date may be before the dates asked about.
- An event with `STATUS:CANCELLED` is not happening, and one with `TRANSP:TRANSPARENT` is shown as free: neither makes anyone busy.

## The slot

- **Busy times end on the minute.** A meeting from 9:00 to 10:00 leaves 10:00 free, so a slot may start the minute another meeting ends, and end the minute the next one starts.
- **Inside the working hours.** The whole slot lies within the working hours on one day; busy times outside them do not matter.
- **The earliest.** Go through the dates in calendar order and each day from the start of the working hours: the slot starts at the first moment when everyone is free for the whole meeting. A free stretch exactly as long as the meeting is enough.

## Output format

Explain briefly, then end your reply with `<answer>` on a line of its own, then the slot as the date, a space and the start and end times joined by `-` (for example `2027-01-12 10:30-13:00`, 24-hour times), then `</answer>` on a line of its own. If no slot fits, put the single line `No slot` between `<answer>` and `</answer>` instead.
