---
name: rank-group
description: Rank a football tournament group from its match results under FIFA or UEFA tiebreakers and save the table as standings.csv.
---

# Rank a group

Count only matches that were played (skip postponed or not yet played ones).

## Each team's record

Played, won, drawn, lost, goals for, goals against, goal difference (for minus against) and points (3 per win, 1 per draw). A team with no counted match has all zeros. Its fair-play score adds, over its own counted matches: −1 per yellow card, −3 per second yellow (indirect red), −4 per direct red, −5 per yellow followed by a direct red. Closer to zero is better.

"Head to head" means points, goal difference and goals scored counted only in the matches between the teams in question. The seed is the order the teams were seeded in (as listed, when nothing else is said); a better seed is a smaller number.

## FIFA rules

1. Points, 2. goal difference, 3. goals scored, all matches.
4.–6. Teams still level on all three form one set: head-to-head points, then goal difference, then goals among that whole set, worked out once and never again for a smaller part of it.
7. Fair play. 8. Seed.

## UEFA rules

1. Points.
2.–4. Teams level on points form a set: head-to-head points, goal difference, goals among that set.
5. If that separates some but leaves two or more still level, apply 2.–4. again over the matches among only those, and repeat.
6.–9. A set that head to head cannot split at all is ranked by goal difference, then goals scored in all matches, then fair play, then seed.

Higher is better for every criterion except the seed.

## The result

Save `standings.csv` in the working folder with the header

```
position,team,played,won,drawn,lost,goals_for,goals_against,goal_difference,points
```

and one row per team of the group, positions 1 to n in rank order, names exactly as given, whole numbers only (a negative goal difference as `-3`).
