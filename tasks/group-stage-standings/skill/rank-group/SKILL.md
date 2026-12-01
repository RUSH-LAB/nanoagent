---
name: rank-group
description: Ranks a football group under FIFA or UEFA tiebreakers, computing standings from match data. Use it when asked to order a group's teams and pick qualifiers.
---

# Rank group

## Task
You receive the tournament name, group letter, matchday cutoff, ruleset (either `fifa` or `uefa`), each team's name and seed, and a list of matches. Each match has a matchday, a status (played or postponed), home/away teams, goals scored, and card counts (yellow, second yellow, red, yellow-red) for both sides. You must rank the group using only eligible matches and write the result to a JSON file.

## Counting matches
- Count only matches with status `played` and matchday number ≤ the cutoff.
- A team with no counted matches gets all zeros for its stats.

## Per‑team statistics
For each team, over its counted matches:
- `played`: number of matches
- `won`, `drawn`, `lost`: from the results
- `goals_for`: goals scored
- `goals_against`: goals conceded
- `goal_difference` = `goals_for` - `goals_against`
- `points` = 3 * won + 1 * drawn
- `fair_play` = -(1 * yellow + 3 * second_yellow + 4 * red + 5 * yellow_red) using only the team's own cards. It is always zero or negative; for example, -2 means two yellow cards (or the equivalent combination).

## Ranking criteria
Higher values are better for every criterion except the seed, where a smaller number is better.

Head‑to‑head (h2h) always means: among a set of teams, count only matches that involved any two of them. Then compute h2h points, h2h goal difference, and h2h goals scored from those matches alone.

### FIFA
1. Points  
2. Goal difference  
3. Goals scored  
4. If teams are level on all three, they form a set. Rank that set by h2h points, h2h goal difference, h2h goals scored, computed once over all matches among the whole set – never recompute for a smaller part.  
5. If still level, fair_play  
6. Seed

### UEFA
1. Points  
2. Teams level on points form a set. Within that set, apply h2h points, h2h goal difference, h2h goals scored.  
3. If this separates some of the set but leaves two or more still level, apply the same three h2h comparisons again, over the matches among only those still level, and repeat.  
4. If a set cannot be split by h2h at all, rank it by goal difference, goals scored (both from all counted matches), fair_play, seed.

When a step fully orders the teams, stop; later criteria are not used.

## Output
Write a JSON file at:
`standings/<tournament>-<group>-md<through_matchday>-<ruleset>.json`
using the exact tournament name, group letter, cutoff number, and ruleset (lowercase) from the input.

The file must be a JSON object with exactly these keys:
- `tournament`: the tournament name
- `group`: the group letter
- `through_matchday`: the cutoff number
- `ruleset`: `"fifa"` or `"uefa"`
- `rows`: list of row objects in rank order, each with keys:
  - `position` (1‑based)
  - `team`
  - `played`, `won`, `drawn`, `lost`, `goals_for`, `goals_against`, `goal_difference`, `points`, `fair_play`
- `qualified`: list of the two team names finishing first and second, in that order

No extra keys are allowed.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "tournament": "<string>",
  "group": "<the group's letter, e.g. B>",
  "through_matchday": <a whole number: count only matches of matchday 1 to this one, inclusive>,
  "ruleset": "<one of fifa, uefa>",
  "rows": [
    {
      "position": <a whole number: 1 to the number of teams, top first>,
      "team": "<string>",
      "played": <a whole number: counted matches played>,
      "won": <a whole number: counted matches won>,
      "drawn": <a whole number: counted matches drawn>,
      "lost": <a whole number: counted matches lost>,
      "goals_for": <a whole number: goals scored in counted matches>,
      "goals_against": <a whole number: goals conceded in counted matches>,
      "goal_difference": <a whole number: goals_for - goals_against>,
      "points": <a whole number: 3 per win + 1 per draw>,
      "fair_play": <a whole number: -(yellow + 3*second_yellow + 4*red + 5*yellow_red) over counted matches; 0 or less>
    }
  ],
  "qualified": [
    "<string>"
  ],
  "path": "<the path of the file you wrote besides answer.json, relative to your working directory, such as reports/x.json (never absolute)>"
}
```

Its fields:

- `tournament` (text)
- `group` (text): The group's letter, e.g. B
- `through_matchday` (whole number): Count only matches of matchday 1 to this one, inclusive
- `ruleset` (one of `fifa`, `uefa`): The tiebreaker ruleset
- `rows` (list): One row per team of the group, in rank order, best first
  - `position` (whole number): 1 to the number of teams, top first
  - `team` (text)
  - `played` (whole number): Counted matches played
  - `won` (whole number): Counted matches won
  - `drawn` (whole number): Counted matches drawn
  - `lost` (whole number): Counted matches lost
  - `goals_for` (whole number): Goals scored in counted matches
  - `goals_against` (whole number): Goals conceded in counted matches
  - `goal_difference` (whole number): goals_for - goals_against
  - `points` (whole number): 3 per win + 1 per draw
  - `fair_play` (whole number): -(yellow + 3*second_yellow + 4*red + 5*yellow_red) over counted matches; 0 or less
- `qualified` (list): The teams at positions 1 and 2, in that order
- `path` (text): The saved file, standings/<tournament>-<group>-md<through_matchday>-<ruleset>.json
