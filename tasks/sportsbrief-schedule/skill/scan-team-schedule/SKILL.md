---
name: scan-team-schedule
description: Go through a team's schedule calendar for the stretch someone asks about and report its games, back-to-backs, longest road trip and longest homestand.
---

# Scanning a team's schedule

Someone follows a team and has the schedule calendar its website offers for download, an `.ics` file. They ask about a stretch of it: a month, a range of dates or the whole calendar. Report how many games the team plays in that stretch, its back-to-backs, its longest road trip and its longest homestand.

## Reading the calendar

- Each `VEVENT` is one calendar entry. `SUMMARY` names it and `DTSTART` is when it starts. A long line may be folded onto the next one, which then starts with a space.
- A game's summary is `<visiting team> at <home team>`, such as `Harbor Lynx at Summit Foxes`. The team whose calendar it is appears in every game: it is at home when it is named second and away when it is named first. An entry with any other kind of summary (a fan fest, a ticket sale, a watch party) is not a game.
- An entry with `STATUS:CANCELLED` was called off. Leave it out completely, as if it were not in the calendar. A game that was moved is a cancelled entry on the old date and a new entry on the new date, which may sit anywhere in the file.
- A game's date is the date of its start in the calendar's own time zone, the one on the `X-WR-TIMEZONE` line. A `DTSTART` that ends in `Z` is in UTC, so convert it before taking the date: `20261108T013000Z` in `America/Chicago` is 7:30 p.m. on November 7, and that game belongs to November 7. Daylight saving time is part of the zone.

## The stretch

Both ends count: "in January" is January 1 through January 31, and "from the 12th through the 25th" includes both days. Only games dated inside the stretch count, for everything below: a road trip, a homestand or a back-to-back that runs past either end of the stretch is cut there.

## What to report

Put the games of the stretch in order of start time, whatever their order in the file.

- **Games**: how many, and how many of them at home and away.
- **Back-to-back**: two games on consecutive dates, with no day off between them. Three games on three straight days are two back-to-backs.
- **Road trip**: a run of away games in a row, with no home game between them. Days off between the games don't break it. The longest road trip is the run with the most games, and when several runs tie, the earliest of them.
- **Homestand**: the same for home games.

## Output format

Explain briefly, then end your reply with `<answer>` on a line of its own, these lines, and `</answer>` on a line of its own:

```
<answer>
Games: 14 (8 home, 6 away)
Back-to-backs: 2
Nov 3-4
Nov 30-Dec 1
Longest road trip: 4 games, Nov 10 to Nov 17
Longest homestand: 1 game, Nov 19 to Nov 19
</answer>
```

- `Games:` the number of games, then the home and away counts in parentheses.
- `Back-to-backs:` how many there are, then one line for each, earliest first: its first date, a hyphen and its second date. A date is the month's three-letter English abbreviation and the day with no leading zero (`Nov 3`). When both dates are in the same month the second one is the day alone (`Nov 3-4`); otherwise it has its month too (`Nov 30-Dec 1`). With no back-to-back the line is `Back-to-backs: 0` and no date lines follow.
- `Longest road trip:` and `Longest homestand:` the number of games in the run (`1 game`, `4 games`), a comma, then the date of its first game, ` to ` and the date of its last game. A one-game run gives the same date twice. When the stretch has no away game the line is `Longest road trip: none`, and when it has no home game, `Longest homestand: none`.
