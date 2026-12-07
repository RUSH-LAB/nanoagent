---
name: audit-league-standings
description: Work out a league table from match results, with the league's own points for a win, draw and loss and a fixed order of tie-breakers.
---

# League standings

The results come in the organizer's message ("Rovers beat Athletic 3-1", "Celtic and Eagles drew 1-1") or as the league app's export, `results.csv`, with the columns `Date`, `Home`, `Home Score`, `Away Score`, `Away`. The message says which teams are in the league and how many points a win, a draw and a loss earn. Use those numbers: leagues differ (2 for a win, or a point for a loss).

## Each team

Every team in the league is in the table, including a team that has not played yet (all zeros). For each team:

- **played**: its matches;
- **points**: the league's win, draw or loss points for each match;
- **for** and **against**: the goals it scored and conceded, summed over its matches;
- **difference**: for minus against.

## Order

Rank by, in this order:

1. points, most first;
2. goal difference, highest first;
3. goals for, most first;
4. team name in alphabetical order (A before B), which always settles what is left.

Head-to-head results are not used. Ranks are 1, 2, 3, ... down the sorted table; no two teams share a rank.

## Output format

End your reply with `<answer>` on a line of its own, then one line per team in rank order, then `</answer>` on a line of its own. Each line is the rank, `. `, the team name as the league writes it, `: played `, `, points `, `, for `, `, against `, `, difference ` with each number after its label (a negative difference with its minus sign):

```
<answer>
1. Dynamo: played 3, points 7, for 4, against 2, difference 2
2. Eagles: played 5, points 7, for 6, against 5, difference 1
3. Athletic: played 3, points 4, for 4, against 4, difference 0
</answer>
```
