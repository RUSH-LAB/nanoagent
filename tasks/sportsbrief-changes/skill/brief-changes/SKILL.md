---
name: brief-changes
description: 'Summarizes what changed for followed teams from a league event feed: finals, schedule changes, and player availability. Use it when asked to brief someone on updates since their last visit.'
---

# Brief changes

## Task

Brief someone who follows certain teams about what changed since a given visit time, using only the league feed events supplied in the prompt. An event is news only if published strictly after the visit time; an event at exactly that time is not news. You may use a shell or Python to work out the answer.

## Keeping events

- Keep a final or schedule-change event only when one of the followed teams is the game's home or away team.
- Keep an availability event only when the player's team is one of the followed teams.
- Drop every other event.
- A larger sequence number means a later event; a later event about the same game or player supersedes an earlier one, so keep the latest word.

## Finals

For each game with at least one kept final event, take that game's kept final with the largest sequence number. Use it for the game, home team, away team, home score, away score, and publication time. The home score and away score are whole numbers. Order the entries by publication time ascending (earliest first), then by game id.

## Schedule changes

For each game with at least one kept postponed or rescheduled event, take the kept schedule event with the largest sequence number. Use it for the game, home team, away team, whether the status is postponed or rescheduled, the new date when rescheduled (null when postponed), and publication time. List it only when the game has no kept final with a larger sequence number than that schedule event. Order by publication time ascending, then by game id.

## Player availability

For each player with at least one kept availability event, take that player's kept event with the largest sequence number. Use it for the player's name, team, status (`out`, `questionable`, `probable`, or `available`), and publication time. Order players by the full name exactly as the feed spells it, in ordinary text order (first name part first), not by surname.

## Answer rules

Preserve the feed identifier, the followed teams, and the visit time exactly as supplied, keeping the team order. Use an empty list for any of the three update lists that has no entries. The result is unchanged exactly when all three update lists are empty.

## Snapshot file

Beside the answer, leave a snapshot JSON file at `changes/<feed>-<visit time with '-' and ':' removed>.json`. If the file already exists, leave it exactly as it is. If you create it, use a JSON object with exactly the top-level keys `events`, `feed`, `feed_sha256`, `since`, `written_at`. The `events` value is the list of all events from the supplied feed, in feed order. Each event object has exactly the keys `at`, `away`, `away_score`, `game`, `home`, `home_score`, `kind`, `new_date`, `player`, `seq`, `status`, `team`.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "feed": "<one of feed-a, feed-b>",
  "teams": [
    "<one of Bayou Herons, Canyon Hawks, Delta Otters, Harbor Lynx, Lakeside Cranes, Prairie Bison, Ridge Wolves, Summit Foxes>"
  ],
  "since": "<the task's since, as given>",
  "finals": [
    {
      "game": "<string>",
      "home": "<one of Bayou Herons, Canyon Hawks, Delta Otters, Harbor Lynx, Lakeside Cranes, Prairie Bison, Ridge Wolves, Summit Foxes>",
      "away": "<one of Bayou Herons, Canyon Hawks, Delta Otters, Harbor Lynx, Lakeside Cranes, Prairie Bison, Ridge Wolves, Summit Foxes>",
      "home_score": <a whole number: the home team's points, from the latest final for the game>,
      "away_score": <a whole number: the away team's points, from the latest final for the game>,
      "at": "<when that latest final was published>"
    }
  ],
  "schedule_changes": [
    {
      "game": "<string>",
      "home": "<one of Bayou Herons, Canyon Hawks, Delta Otters, Harbor Lynx, Lakeside Cranes, Prairie Bison, Ridge Wolves, Summit Foxes>",
      "away": "<one of Bayou Herons, Canyon Hawks, Delta Otters, Harbor Lynx, Lakeside Cranes, Prairie Bison, Ridge Wolves, Summit Foxes>",
      "status": "<one of postponed, rescheduled>",
      "new_date": <text or null: the new day when rescheduled, YYYY-MM-DD; null when postponed>,
      "at": "<when that latest schedule event was published>"
    }
  ],
  "availability": [
    {
      "player": "<the player's name as the feed spells it>",
      "team": "<one of Bayou Herons, Canyon Hawks, Delta Otters, Harbor Lynx, Lakeside Cranes, Prairie Bison, Ridge Wolves, Summit Foxes>",
      "status": "<one of out, questionable, probable, available>",
      "at": "<when that latest status was published>"
    }
  ],
  "unchanged": <true or false: true exactly when all three lists are empty>
}
```

Its fields:

- `feed` (one of `feed-a`, `feed-b`): The task's feed, as given
- `teams` (list): The task's teams, as given and in the given order
- `since` (text): The task's since, as given
- `finals` (list): One entry per followed game with a final after the visit, ordered by at ascending (earliest first), then by game id; [] for none
  - `game` (text)
  - `home` (one of `Bayou Herons`, `Canyon Hawks`, `Delta Otters`, `Harbor Lynx`, `Lakeside Cranes`, `Prairie Bison`, `Ridge Wolves`, `Summit Foxes`): The home team
  - `away` (one of `Bayou Herons`, `Canyon Hawks`, `Delta Otters`, `Harbor Lynx`, `Lakeside Cranes`, `Prairie Bison`, `Ridge Wolves`, `Summit Foxes`): The away team
  - `home_score` (whole number): The home team's points, from the latest final for the game
  - `away_score` (whole number): The away team's points, from the latest final for the game
  - `at` (text): When that latest final was published
- `schedule_changes` (list): One entry per followed game whose latest event after the visit is a schedule change, ordered by at ascending (earliest first), then by game id; [] for none
  - `game` (text)
  - `home` (one of `Bayou Herons`, `Canyon Hawks`, `Delta Otters`, `Harbor Lynx`, `Lakeside Cranes`, `Prairie Bison`, `Ridge Wolves`, `Summit Foxes`): The home team
  - `away` (one of `Bayou Herons`, `Canyon Hawks`, `Delta Otters`, `Harbor Lynx`, `Lakeside Cranes`, `Prairie Bison`, `Ridge Wolves`, `Summit Foxes`): The away team
  - `status` (one of `postponed`, `rescheduled`): The game's latest schedule status after the visit
  - `new_date` (text or null): The new day when rescheduled, YYYY-MM-DD; null when postponed
  - `at` (text): When that latest schedule event was published
- `availability` (list): One entry per followed player with a status after the visit, ordered by the player field's full text in plain string order (first name first); [] for none
  - `player` (text): The player's name as the feed spells it
  - `team` (one of `Bayou Herons`, `Canyon Hawks`, `Delta Otters`, `Harbor Lynx`, `Lakeside Cranes`, `Prairie Bison`, `Ridge Wolves`, `Summit Foxes`): The player's team
  - `status` (one of `out`, `questionable`, `probable`, `available`): The player's latest status after the visit
  - `at` (text): When that latest status was published
- `unchanged` (true or false): true exactly when all three lists are empty
