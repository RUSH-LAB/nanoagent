---
name: catch-up-brief
description: Catch a fan up on what changed for the teams they follow since their last visit, from the league's event log.
---

# Catching a fan up from the league's event log

A fan names the teams they follow and when they last checked, and attaches the league's event log, a CSV. Brief them on what changed since then.

## The log

One row per event, in the order the league published them (the `seq` column; later rows are later). `at` is the publishing time in UTC (`2026-11-03T00:00:00Z`). `kind` is one of:

- `final`: game `game` ended `home` `home_score`, `away` `away_score`. A later final for the same game corrects an earlier one.
- `postponed`: game `game` between `home` and `away` is postponed.
- `rescheduled`: game `game` is moved to `new_date`.
- `availability`: `player` of `team` is now `out`, `questionable`, `probable` or `available`.

Columns a kind does not use are empty.

## Steps

1. The fan gives their last visit in their own local time; convert it to UTC (with the offset in force on that date, e.g. New York is UTC−5 in November). Keep only events published **strictly after** it. An event at exactly the visit time was already seen.
2. Keep only events about a followed team: the home **or** away team of a game event, the player's team of an availability event.
3. **Finals.** For each game with a kept final, report its latest final (the last in the log).
4. **Schedule changes.** For each game with a kept postponed or rescheduled event, take the latest such event. Report it only if the game has no kept final that comes after it in the log; a later final settles the game.
5. **Availability.** For each player with a kept availability event, report their latest status.

## Order

- Finals by the time of the reported event, earliest first; on equal times by game id.
- Schedule changes the same way.
- Players by their full name as the log spells it, in plain A to Z order of that text (first name first).

## Output format

Explain briefly, then end the reply with `<answer>`, one line per entry (all finals, then schedule changes, then players, each in the order above), and `</answer>`, each on a line of its own. Teams and players are written exactly as in the log, home team first:

```
<answer>
Final g12: Home Team 101, Away Team 99
Postponed g13: Home Team vs Away Team
Rescheduled g14: Home Team vs Away Team, now 2026-11-20
Player First Last (Team Name): questionable
</answer>
```

If nothing is left to report, the only line is `Nothing new`.
