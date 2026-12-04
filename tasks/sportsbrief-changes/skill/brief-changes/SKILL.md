---
name: brief-changes
description: Brief a fan on what changed for the teams they follow since their last visit, from a league's event log of finals, schedule changes and player availability.
---

# Brief the changes since a visit

The league's log is a list of events in publishing order. Each has a time (UTC) and a kind:

- **final**: a game id, the home team and score, the away team and score;
- **postponed**: a game id, home and away team;
- **rescheduled**: a game id, home and away team and the new date;
- **availability**: a player, their team and a status (out, questionable, probable or available).

## Steps

1. Keep only events published strictly after the last visit. An event at exactly the visit time was already seen.
2. Keep only events about a followed team: the home or away team of a game event, the player's team of an availability event.
3. **Finals.** For each game with a kept final, report its latest final (the last one in the log: a later final corrects an earlier one).
4. **Schedule changes.** For each game with a kept postponed or rescheduled event, take the latest such event. Report it only if the game has no kept final that comes after it in the log (a final settles the game).
5. **Availability.** For each player with a kept availability event, report their latest status.

## Order

- Finals by the time of the reported event, earliest first; on equal times by game id.
- Schedule changes the same way.
- Players by their full name as the log spells it, in plain A to Z order of that text (first name first, so "Mara Okafor" comes before "Rosa Quintero").

## The reply

End the reply with the brief, one line per entry: all finals, then schedule changes, then players, each in the order above. Teams and players are written exactly as in the log, home team first.

```
Final g12: Home Team 101, Away Team 99
Postponed g13: Home Team vs Away Team
Rescheduled g14: Home Team vs Away Team, now 2026-11-20
Player First Last (Team Name): questionable
```

If nothing is left to report, end with the single line `Nothing new`.
