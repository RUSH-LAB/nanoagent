---
name: find-eliminated
description: Find which teams of a league division are mathematically out of first place, from the league's team list and schedule export, and prove each.
---

# Find eliminated teams

A team is eliminated when it can no longer finish first in its division, even tied for first, whatever happens in the games still to play. For every team of the division you are asked about, decide whether it is eliminated, and prove each elimination.

## The league's files

- `teams.csv`: columns `Team,Division`, one row per team in the league.
- `schedule.csv`: the league site's schedule export, columns `Date,Time,Field,Home,Away,Home Score,Away Score,Status`, one row per scheduled game.

Read the schedule this way:

- A row with status `Final` is a game played: the team with the higher score won it. There are no ties.
- A row with an empty status and no scores is a game still to play.
- A row with status `Postponed` is never played on that row: when the game is made up, the makeup is a row of its own further down the schedule (a game still to play, or a `Final` once played). Count each game once, on its makeup row.
- A row with status `Cancelled` is a game that will never be played.

Only wins matter; losses never enter the decision.

## Deciding a team

Take a team x of the division. Its **best finish** is its wins plus every game it still has to play, against teams of either division: a game against the other division can still be a win for x.

First place is decided among the division's own teams only. Team x is eliminated exactly when some group R of one or more other teams of its division has

    (W + G) / S > best finish of x

where W is the total wins of R's teams, G the number of games still to play in which both teams are in R, and S the number of teams in R. Those G games each give a win to some team of R, so some team of R must end with more wins than x can reach. R is the proof. Games R's teams play against x or against teams outside R never count in G.

- The comparison is strict. A group that only brings x level, as when x's best finish equals a rival's wins, proves nothing: a tie for first is still first.
- Compare exactly: compare W + G with S times the best finish, never rounded averages.
- A team can be out without any single rival having more wins than its best finish: check groups, not only single rivals. With a division of a handful of teams, testing every group is quick.
- If no group proves it, the team is alive.

## Output format

End your reply with `<answer>`, then one line per team of the asked division, sorted by team name in plain character order, then `</answer>`, each on a line of its own. A team's line is `<team>: alive` or `<team>: eliminated by <teams of R>`, the teams of R written with `, ` between them, in any order. Any group that proves the elimination is right. Write team names exactly as `teams.csv` does.

For example:

```
<answer>
Bears: eliminated by Lions, Wolves
Lions: alive
Wolves: alive
</answer>
```
