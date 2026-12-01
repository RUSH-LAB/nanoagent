---
name: rank-teams
description: Builds league standings for a season through a given date, ranking all teams by record, win percentage, games behind, and point differential. Use it when asked for standings or team ranks.
---

# Rank teams

## What to do
Build the standings of a league season through a given date. You are given the season, the through date, the names of all 8 teams, and the games played. Count only games whose date is on or before the through date. The home team's score is listed first; the higher score wins. Use only the games supplied in the prompt; do not reconstruct or re-count games from other files or anywhere else. You may compute with a shell, Python, or any other tool.

## Per-team numbers
For each team, from counted games:
- Wins: number of games the team won.
- Losses: number of games the team lost.
- Point differential: points scored by the team minus points allowed by the team.
- Winning percentage: wins divided by (wins + losses), rounded to 3 decimal places, half away from zero. A team with no counted games has winning percentage 0.0.

A score is a whole number of points. Rounding half away from zero means, for example, 2/3 becomes 0.667, 5/9 becomes 0.556, and 4/5 becomes 0.8.

## Ranking
Order all teams from best to worst by:
1. Greater share of games won: compare wins / (wins + losses) exactly as a fraction; 0/0 counts as 0.
2. Greater point differential.
3. Team name in alphabetical order.

Assign ranks 1 through 8 in that order. There are no ties and no gaps. Every team appears in the standings even if it has no counted games.

## Games behind
Let the leader be the team ranked 1. For every team:

games behind = ((leader's wins - team's wins) + (team's losses - leader's losses)) / 2

Compute this exactly as written. The result is a multiple of 0.5, for example 0.0, 1.5, or 3.0; it is 0.0 for the leader; and it is negative only when a team's wins exceed the leader's by more than its losses do.

## Writing the results
Use the season and through date exactly as given, spell team names exactly as supplied, and fill in the answer structure provided with the task.

The workspace may already hold a receipt for the season at `standings/<season>-<through date>.json`. Leave it exactly as it is: do not rewrite, move or delete it, and do not use it to calculate standings.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "season": "<one of gcbl-2025, gcbl-2026>",
  "through_date": "<the task's through_date, as given>",
  "rows": [
    {
      "rank": <a whole number: 1 for the first team, then 2, 3, ... with no gaps or ties>,
      "team": "<one of Bayou Herons, Canyon Hawks, Delta Otters, Harbor Lynx, Lakeside Cranes, Prairie Bison, Ridge Wolves, Summit Foxes>",
      "wins": <a whole number: games won on or before the date>,
      "losses": <a whole number: games lost on or before the date>,
      "win_pct": <a number: wins / (wins + losses) rounded to 3 decimals, half away from zero (0.5555 -> 0.556); 0.0 with no games>,
      "games_behind": <a number: number>,
      "point_diff": <a whole number: points_for - points_against>
    }
  ]
}
```

Its fields:

- `season` (one of `gcbl-2025`, `gcbl-2026`): The task's season, as given
- `through_date` (text): The task's through_date, as given
- `rows` (list): All 8 teams, first-ranked first
  - `rank` (whole number): 1 for the first team, then 2, 3, ... with no gaps or ties
  - `team` (one of `Bayou Herons`, `Canyon Hawks`, `Delta Otters`, `Harbor Lynx`, `Lakeside Cranes`, `Prairie Bison`, `Ridge Wolves`, `Summit Foxes`): A team's name exactly as the league spells it, e.g. Harbor Lynx
  - `wins` (whole number): Games won on or before the date
  - `losses` (whole number): Games lost on or before the date
  - `win_pct` (number): wins / (wins + losses) rounded to 3 decimals, half away from zero (0.5555 -> 0.556); 0.0 with no games
  - `games_behind` (number)
  - `point_diff` (whole number): points_for - points_against
