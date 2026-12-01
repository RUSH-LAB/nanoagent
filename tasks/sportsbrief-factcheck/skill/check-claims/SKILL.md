---
name: check-claims
description: Checks one-sentence basketball box-score claims against a game, labeling each supported, contradicted, or not_found. Use when asked to verify a game's stats.
---

# Check claims

## Job

You are given a game identifier, a box score, and ten one-sentence claims about that game. For each claim, decide from the box score alone whether the claim is supported, contradicted, or not_found, and note the number the box score gives for the claim's subject and stat. Use a shell or Python if helpful; work it out yourself from the supplied data.

## Reading the claims

Each claim names one subject and one stat, and compares that stat with a number.

- Subject: a player, named exactly as in the box score, or a team, named as "The <team>".
- Stat: points, rebounds, assists, or minutes.
- "at least N" means the stat is N or more.
- "more than N" means the stat is greater than N.
- "exactly N" means the stat is equal to N.
- "at most N" means the stat is N or less.
- "fewer than N" means the stat is less than N.
- A stat equal to N satisfies "at least", "exactly", and "at most"; it fails "more than" and "fewer than".

## Looking up the number

- For a player, the number is that player's stat on their line in the box score.
- For a team, the number is the team's points: the score listed for that team. The box score gives no other stat for a team.
- There is no number when:
  - the player has no line in this game;
  - the team is not one of the two teams that played;
  - the claim asks for a team's rebounds, assists, or minutes.

## Labeling

- supported: the number exists and satisfies the comparison.
- contradicted: the number exists but does not satisfy the comparison.
- not_found: there is no number for the claim's subject and stat.
- observed: the number looked up, or null for a not_found claim.

Preserve the game identifier exactly as supplied. Preserve claim ids and the wording of each claim exactly as supplied. Always produce a verdict for every claim; every case can be answered.

## Output files

Write `answer.json` as required.

Also write a factcheck JSON file. Its path is `factcheck/<game>.json`, where `<game>` is the exact game identifier from the task.

The factcheck file must have exactly these keys:

- `game`: the game identifier exactly as supplied.
- `data_sha256`: the exact SHA-256 value supplied with the case.
- `box_score`: an object with exactly these keys:
  - `home_team`: the home team name exactly as supplied.
  - `away_team`: the away team name exactly as supplied.
  - `home_score`: the home team's score exactly as supplied.
  - `away_score`: the away team's score exactly as supplied.
  - `players`: an array of player objects in the supplied order. Each player object must have exactly these keys: `player`, `team`, `minutes`, `points`, `rebounds`, `assists`. `team` is the player's team's full name, exactly as `home_team` or `away_team` gives it; the four stats are whole numbers.
- `claims`: an array of claim objects in the supplied order. Each claim object must have exactly these keys: `id` and `text`.
- `written_at`: the exact timestamp supplied with the case.

Do not add, omit, reorder, or change any key or value.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "game": "<the game identifier, exactly as given>",
  "verdicts": [
    {
      "claim": "<a claim's id as the game lists it, e.g. c04>",
      "label": "<one of supported, contradicted, not_found>",
      "observed": <a whole number or null: the number the box score gives for the claim's subject and stat, or null when the claim is not_found>
    }
  ]
}
```

Its fields:

- `game` (text): The task's game identifier, exactly as given
- `verdicts` (list): One verdict per claim, in id order
  - `claim` (text): A claim's id as the game lists it, e.g. c04
  - `label` (one of `supported`, `contradicted`, `not_found`): the claim's verdict
  - `observed` (whole number or null): The number the box score gives for the claim's subject and stat; null when the claim is not_found
