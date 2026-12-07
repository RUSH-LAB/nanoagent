---
name: schedule-meetings
description: Fit a week's meetings into rooms and people's calendars, holding as many meetings as possible, from meetings.csv, rooms.csv and busy.csv, and save schedule.csv.
---

# Scheduling a week's meetings

You get three files:

- `meetings.csv`: each meeting to schedule this week: its title, its attendees (separated by `; `), how many hours it lasts, the fewest seats its room must have, and the weekday it must be on, if any (blank: any weekday).
- `rooms.csv`: each room and its seats.
- `busy.csv`: everyone's calendar, one line per busy block: the person, the weekday, and the block's start and end (`12:00` to `14:00` is busy from 12 to 14, so free again at 14:00).

Usually not every meeting fits. Choose which to hold and give each held meeting a weekday (Monday to Friday), a start time and a room, holding **as many meetings as possible**; any schedule holding that many is fine. Meetings left out are simply not held.

## The rules

- Meetings start on the hour, at 9:00 or later, and end by 17:00.
- A meeting with a weekday is held on that day.
- The room has at least the meeting's seats.
- Every attendee is free for every hour of the meeting.
- Two meetings that share an attendee do not overlap, and two meetings in the same room do not overlap. One ending exactly when the other starts is fine.

A first-come schedule (each meeting in turn taking the first slot that fits) often holds fewer than possible: search for the most, for example by trying all choices with backtracking.

## Output format

Save `schedule.csv` in the working folder: a header line `meeting,day,start,end,room`, then one line per held meeting (in any order): its title as in `meetings.csv`, the weekday (`Monday` ... `Friday`), its start and end as whole hours (`14:00`, `16:00`), and the room as in `rooms.csv`.
