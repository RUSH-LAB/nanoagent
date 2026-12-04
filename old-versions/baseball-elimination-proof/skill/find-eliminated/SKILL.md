---
name: find-eliminated
description: Finds baseball teams mathematically eliminated from first place and gives each a group certificate proving it. Use it when asked who is out of a division race.
---

# Find eliminated

## Task

You are given a baseball division's current standings and remaining schedule in plain English. Decide for every team whether it can still finish with the most wins, counting a tie for most wins as possible. For an eliminated team, give a nonempty group of other teams that proves it. For every other team, classify it as alive.

## Data and tools

All data you need is in the message. Use team names exactly as they are written there. You can use a shell, Python, or scratch calculations; no special tools or files are required.

## Elimination rule

A team's best possible finish is its current wins plus every game it still has left to play.

For a checked team x, let R be a nonempty group of other teams in the same division. Compute:

- W = total current wins of the teams in R.
- G = number of remaining games in which both opponents are in R.
- S = number of teams in R.

R proves x is eliminated if:

(W + G) / S > x's best possible finish

The comparison is strict. If it is only equal, that group does not prove elimination, because a tie for first is still possible.

Games against teams outside the division count in x's best possible finish, but they never add to G in a certificate.

## Checking a team

For each team x:

1. Compute its best possible finish.
2. Find any nonempty R satisfying the rule.
   - If some other team already has more current wins than x's best possible finish, that team alone is a valid certificate. If several do, use the one with the most wins.
   - Otherwise, test groups of rivals. Start with rivals that have the most wins, adding one at a time (top 2, top 3, ...), and also try groups whose members still play many games against each other. You may enumerate every nonempty subset of the other division teams to be certain; with a normal division this is quick.
3. If a satisfying R exists, x is eliminated and R is the certificate.
4. If none of the groups you check satisfies the strict inequality, x is alive.

## Exact arithmetic and classification

Use exact arithmetic: compare W + G to x's best possible finish times S, or use fractions. Do not round or use approximations.

A certificate never contains the checked team itself and has no duplicate team names. Every team is classified exactly once: eliminated with one certificate, or alive.

Keep reasoning brief, about one line per team.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "eliminated": [
    {
      "team": "<an eliminated team>",
      "certificate": [
        "<a team in the group R>"
      ]
    }
  ],
  "alive": [
    "<a team that is not eliminated>"
  ]
}
```

Its fields:

- `eliminated` (list): Every mathematically eliminated team, each with its certificate
  - `team` (text): An eliminated team
  - `certificate` (list): The group R that proves it
- `alive` (list): Every team that can still finish first or tied for first

List `eliminated` sorted by `team`, A to Z (plain character order, as Python's sorted() gives).

List `alive` sorted A to Z. Any valid certificate is accepted, its teams in any order.
