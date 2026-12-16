---
name: schedule-meetings
description: Fit a week's meetings into rooms and people's calendars, holding as many meetings as possible, from the meetings and rooms someone describes and their calendar exports, and save schedule.csv.
---

# Scheduling a week's meetings

You get:

- the meetings to schedule this week, as the person describes them: each one's title, its attendees, how long it lasts in whole hours, how many seats its room needs, and the weekday it must be on, if any;
- the rooms and how many seats each has;
- each attendee's calendar for the week as an `.ics` export, one file per person (named after them). Each event (`BEGIN:VEVENT` ... `END:VEVENT`) blocks that person from its `DTSTART` to its `DTEND`, local time, written `20261207T120000` for 12:00 on Monday 7 December; an event from 12:00 to 14:00 leaves them free again at 14:00. A person with no events that day is free all day.

Usually not every meeting fits. Choose which to hold and give each held meeting a weekday (Monday to Friday), a start time and a room, holding **as many meetings as possible**; any schedule holding that many is fine. Meetings left out are simply not held.

## The rules

- Meetings start on the hour, at 9:00 or later, and end by 17:00.
- A meeting with a weekday is held on that day.
- The room has at least the meeting's seats.
- Every attendee is free for every hour of the meeting.
- Two meetings that share an attendee do not overlap, and two meetings in the same room do not overlap. One ending exactly when the other starts is fine.

A first-come schedule (each meeting in turn taking the first slot that fits) often holds fewer than possible: search for the most, for example by trying all choices with backtracking.

## Output format

Save `schedule.csv` in the working folder: a header line `meeting,day,start,end,room`, then one line per held meeting (in any order): its title as the person wrote it, the weekday (`Monday` ... `Friday`), its start and end as whole hours (`14:00`, `16:00`), and the room's name.
