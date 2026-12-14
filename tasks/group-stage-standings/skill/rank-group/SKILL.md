---
name: rank-group
description: Rank a football tournament's group from its results under the FIFA or UEFA tiebreakers, at the end or after a given matchday.
---

# Ranking a group

You get the group's teams with their seeds from the draw (seed 1 best) and its results (usually a results sheet with columns `matchday`, `home`, `away`, `status` (`played` or `postponed`), `home_goals`, `away_goals`, and each side's cards: `home_yellow`, `home_second_yellow`, `home_red`, `home_yellow_red` and the same for `away`). Work the table out in code: the tiebreakers are easy to get subtly wrong by eye.

## Counted matches

Count only matches with status `played`, and only up to the matchday asked about (all matchdays when none is named). A postponed match counts for nobody.

## Each team's record

A win is worth 3 points, a draw 1, a loss 0. Goal difference is goals scored minus goals conceded. Fair-play points are a team's own cards over its counted matches: −1 per yellow, −3 per second yellow, −4 per red, −5 per yellow then direct red. Higher fair-play points are better (0 beats −2).

Head to head means points, goal difference and goals scored counted only in the counted matches among the teams of the set in question.

## FIFA tiebreakers

1. Points, over every counted match.
2. Goal difference, over every counted match.
3. Goals scored, over every counted match.
4. Head-to-head points: the teams still level on 1 to 3 form one set, and this and the next two steps count only the matches among that whole set, computed once. Never recompute them for a smaller part of the set.
5. Head-to-head goal difference.
6. Head-to-head goals scored.
7. Fair-play points.
8. The better seed (the smaller number).

## UEFA tiebreakers

1. Points.
2. Head-to-head points: the teams level on points form a set, and this and the next two steps count only the matches among that set.
3. Head-to-head goal difference.
4. Head-to-head goals scored.
5. If 2 to 4 separate some of them but leave two or more still level, apply 2 to 4 again over the matches among only those still level, and repeat as long as it splits them.
6. A set that 2 to 4 cannot split at all is ranked by goal difference over every counted match,
7. then goals scored over every counted match,
8. then fair-play points,
9. then the better seed.

## Output format

End your reply with the table inside `<answer>` and `</answer>`: one line per team in rank order, every team of the group once, each written `position. team: points`, for example `1. Riverside Rovers: 7`. The position runs from 1, the team's name is exactly as given, and the points are its points over the counted matches. Nothing else goes inside the block.
