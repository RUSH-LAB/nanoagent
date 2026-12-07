---
name: rank-teams
description: Build a league's standings through a given date from its schedule with results, with records, winning percentage, games behind and point differential.
---

# League standings

You get the league's schedule (`Date`, `Home`, `Away`, `Home score`, `Away score`; scores are blank for games not yet played) and the date the standings are through. Every team that appears in the schedule is in the standings, even one that hasn't played yet.

## Per team

Count only played games on or before the date. The higher score wins.

- **Record**: wins and losses.
- **Point differential**: points scored minus points allowed.
- **Winning percentage**: wins ÷ (wins + losses), rounded to 3 decimals with halves rounding up (5/9 is 0.556); 0.000 for a team with no games.

## Ranking

Best first by:

1. The share of games won, compared exactly as a fraction (0-0 counts as 0). 4-2 and 2-1 are equal here: don't compare the rounded percentages or the win counts.
2. Greater point differential.
3. Team name, A to Z.

Ranks run 1, 2, 3, ... with no ties.

## Games behind

For each team, against the team ranked 1: ((leader's wins − team's wins) + (team's losses − leader's losses)) ÷ 2. It is 0.0 for the leader and can be negative when teams have played different numbers of games. Report it as it comes out.

## Output format

Explain briefly, then end the reply with the answer between `<answer>` and `</answer>`, each on a line of its own, one line per team in rank order:

```
<answer>
1. Harbor Lynx: 5-1, 0.833, GB 0.0, +41
2. Ridge Wolves: 4-2, 0.667, GB 1.0, -3
</answer>
```

Each line: the rank and a period, the team's name as the schedule spells it and a colon, then `wins-losses`, the winning percentage with three decimals, `GB` and the games behind with one decimal, and the point differential with its sign (`0` when even).
