---
name: week-plan
description: Plan next week's TV from a list of shows, watching hours and a calendar export, giving the episodes finished each day and how each show ends up.
---

# Plan a week of watching

The person gives the shows they want to watch, in order, with each episode's number and length, when a show leaves its streaming service (if it does), and the hours they watch TV. Their calendar, exported from their calendar app (`calendar.ics`), says when they are busy. The plan is for next week: the Monday to Sunday after today. Work out what gets watched by going through the free slots one at a time; a total of free time against a total of runtime decides nothing.

## Free time

- **Watching hours.** The person says when they watch, such as "7 to 10pm on weeknights". Hours that run past midnight belong to the evening they start on: "Friday 10pm to 1am" ends at 1am on Saturday.
- **Busy time.** Each event in the calendar with a start and an end time makes them busy from its start up to its end. Overlapping events are busy for as long as any of them lasts. Three kinds of event don't make them busy: an all-day event (one with a date but no times), an event shown as free (`TRANSP:TRANSPARENT`), and a cancelled event (`STATUS:CANCELLED`). The calendar holds other weeks' events too: only next week matters.
- **Free slots.** A free slot is a stretch of watching hours with no busy time in it, from where the free time starts to where it stops: an event's start, an event's end, or the watching hours' start or end. Ignore everything outside the watching hours.
- The calendar's times are local times; use them as they are written. A long line in the file may be folded onto the next line, which then starts with a space: join them before reading it.

## Order

- Watch the shows in the order given and each show's episodes in their order.
- A show is finished, or has left, before the next show starts. Never skip ahead to a shorter episode or a later show.

## Fitting episodes into slots

- An episode must fit whole inside one slot: it starts no earlier than the slot's start and ends at or before its end. Within a slot, episodes run back to back from the slot's start.
- If the next episode does not fit in the time left, the rest of the slot is wasted and watching resumes at the next slot.
- An episode cannot span two slots.

## Leaving times

- Before starting an episode, check whether it would end after its show's leaving time. If so, the show is done: its remaining episodes stay unwatched and watching moves to the next show at once, in the same slot if time remains. This check comes before the slot check, so a show can leave in a slot its next episode would not have fit anyway.
- Ending exactly at the leaving time is allowed.

## Days and midnight

An episode counts for the day it ends on. Midnight opens a new day: an episode ending at 00:00 or later counts for the new day.

## How each show ends up

- `finished`: every episode was watched.
- `left`: some episodes are unwatched, and either the leaving check stopped the show, or its leaving time is at or before the end of the week's last free slot (so it left even if it was never reached).
- `out of time`: some episodes are unwatched and neither of those holds.

## Output format

End your reply with `<answer>`, then the lines below, then `</answer>`, each on a line of its own.

First seven lines, one per day from Monday to Sunday: the day, a colon, then the episodes that end that day in the order watched, each as the show's title, a space and the episode number, separated by `, `; or `none`. For example `Tuesday: Low Tide 3, Paper Moons 1`.

Then one line per show in the order given: the title, a colon, then
- `finished` and the weekday and 24-hour time its last episode ended, as in `Paper Moons: finished Thursday 00:20`;
- or `left` or `out of time`, a comma, `unwatched` and the unwatched episode numbers in order, separated by `, `, as in `Orchard Lane: out of time, unwatched 2, 3`.

Write titles exactly as the person does.
