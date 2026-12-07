---
name: week-plan
description: Plan a week of watching from a list of shows and free-time slots, giving the episodes finished each day and how each show ends up.
---

# Plan a week of watching

The person gives the shows they want to watch, in order, with each episode's number and length, when a show leaves its streaming service (if it does), and their free-time slots for the week, Monday to Sunday. Work out what gets watched by going through the slots one at a time; a total of free time against a total of runtime decides nothing.

## Order

- Watch the shows in the order given and each show's episodes in their order.
- A show is finished, or has left, before the next show starts. Never skip ahead to a shorter episode or a later show.

## Fitting episodes into slots

- An episode must fit whole inside one slot: it starts no earlier than the slot's start and ends at or before its end. Within a slot, episodes run back to back from the slot's start.
- If the next episode does not fit in the time left, the rest of the slot is wasted and watching resumes at the next slot.
- Slots never merge, even when one ends exactly when the next begins. An episode cannot span two slots.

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

First seven lines, one per day from Monday to Sunday: the day, a colon, then the episodes that end that day in the order watched, each as the show's title, a space and the episode number, separated by `, `; or `none`. For example `Tuesday: Glass Harbour 3, The Ninth Kitchen 1`.

Then one line per show in the order given: the title, a colon, then
- `finished` and the weekday and 24-hour time its last episode ended, as in `The Ninth Kitchen: finished Thursday 00:20`;
- or `left` or `out of time`, a comma, `unwatched` and the unwatched episode numbers in order, separated by `, `, as in `Saltmarsh: out of time, unwatched 2, 3`.

Write titles exactly as the person does.
