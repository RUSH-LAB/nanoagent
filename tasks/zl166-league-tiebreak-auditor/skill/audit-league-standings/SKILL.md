---
name: audit-league-standings
description: Produces a league standings table from match results, applying win/draw/loss points and tie-breakers. Use it when asked to rank teams from given match scores.
---

# Audit league standings

## Overview

You are given a complete set of match results for a group of teams. Your job is to compute a standings table: for each team, total matches played, points, goals scored, goals conceded, goal difference, and then rank all teams according to specified criteria. The output must be an auditable list that clearly shows how the ranking was derived.

## Input data

The case’s data is provided in your message in plain English. It will include:

- A list of all teams, each identified by a unique team id (a text string).
- A list of completed matches. Each match gives two teams and the number of goals each scored (e.g., "Team A vs Team B: 2–1").
- No other matches exist; this list is the full set of completed matches.

## Points and statistics

For each match:

- A win earns the winning team 3 points.
- A draw earns each team 1 point.
- A loss earns the losing team 0 points.

For each team, compute:

- **Played**: the number of matches it participated in.
- **Points**: the sum of points from all its matches.
- **Goals for**: total goals scored by the team across all matches.
- **Goals against**: total goals conceded by the team across all matches.
- **Goal difference**: goals for minus goals against.

Use integer arithmetic; all these values are whole numbers.

## Ranking

Sort the teams using the following criteria, in this exact order:

1. **Points** descending (higher is better).
2. **Goal difference** descending.
3. **Goals for** descending.
4. **Team id** ascending (lexicographic order, i.e., alphabetical using standard string ordering).

The team id is the tie-breaker only if the first three criteria are equal; it always breaks any remaining tie.

After sorting, assign **one-based ranks** (1, 2, 3, …) to the teams in that sorted order. Because the tie-breakers are applied before assigning ranks, no two teams share the same rank: each team gets a distinct rank equal to its position in the sorted list.

## Ties and ranks

- Do not group tied teams; after the full sort, each team has a unique rank.
- The ranking is strict: even if two teams have identical points, goal difference, and goals for, the team with the lexicographically smaller team id comes first and gets the lower rank.
- Ranks are consecutive integers starting at 1.

## Computation guidelines

- You may use any tools you like (shell, Python, etc.) to parse the data and perform the calculations.
- Read the data carefully: match results are given as complete scores; there is no missing or pending match data.
- Ensure you include **every** team from the teams list, even if no match is available (though in this task there are always matches; if a team has no matches, its played, points, etc. would be zero, but follow the ranking rules).
- The final table must be auditable: each team’s played, points, goals for, goals against, and goal difference should be correct based on the given matches.

Produce the standings list in the required order.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "standings": [
    {
      "rank": <a whole number: one-based ordinal after all tie-breaks>,
      "team": "<team id>",
      "played": <a whole number: matches played>,
      "points": <a whole number: competition points>,
      "goals_for": <a whole number: goals scored>,
      "goals_against": <a whole number: goals conceded>,
      "goal_difference": <a whole number: goals for minus goals against>
    }
  ]
}
```

Its fields:

- `standings` (list): Teams sorted by points, goal difference, goals for, then team id
  - `rank` (whole number): One-based ordinal after all tie-breaks
  - `team` (text): Team id
  - `played` (whole number): Matches played
  - `points` (whole number): Competition points
  - `goals_for` (whole number): Goals scored
  - `goals_against` (whole number): Goals conceded
  - `goal_difference` (whole number): Goals for minus goals against

If the task cannot be done for the case you are given (for example, a match names a team that is not in the list), write `{"refused": "<why>"}` to `answer.json` instead.
