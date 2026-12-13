---
name: whs-handicap-index
description: Work out a golfer's Handicap Index from their hole-by-hole round log and course ratings, using the World Handicap System calculation.
---

# Handicap Index from a round log

A golfer keeps their own scores: a log of rounds, hole by hole, and a file with the rating, slope, pars and stroke indexes of the tees they play. Work out the Handicap Index they should have after their latest round, using the World Handicap System calculation as set out here. Leave out what this calculation doesn't cover: no playing conditions adjustment, no soft or hard cap, and no 9-hole scores.

## Which rounds count

- Go through the rounds in date order. There is at most one round a day.
- A round counts if at least 14 holes were played (a hole with a score). A round with 13 or fewer holes, such as a 9-hole round, is left out entirely: it gets no differential and doesn't count toward the 20.
- Look each round up by its course and tees.

## Adjusted gross score

Each counting round's adjusted gross score is the sum over all 18 holes of:

- **A played hole:** the score, capped at the hole's maximum.
  - Once the golfer has a Handicap Index, the maximum is net double bogey: par + 2 + the strokes the golfer receives on that hole.
  - Before they have one (their first rounds), the maximum is par + 5.
- **A hole not played:** par + the strokes received on that hole (net par), or just par before the golfer has a Handicap Index.

The strokes received come from the Course Handicap, worked out with the Handicap Index in effect before that round (from the rounds before it only):

- Course Handicap = Handicap Index × slope ÷ 113 + (course rating − the tees' par for 18 holes), rounded to the nearest whole number, halves up.
- Spread it over the holes by stroke index: every hole gets the Course Handicap divided by 18, rounded down, and the holes whose stroke index is at most the remainder get one more. A Course Handicap of 22 gives 2 strokes on stroke index 1 to 4 and 1 on the rest.

## Score differential

Differential = 113 ÷ slope × (adjusted gross score − course rating), rounded to the nearest tenth, halves up.

## Handicap Index

After each counting round, the Handicap Index is worked out from the most recent 20 differentials (all of them if fewer):

| Differentials on record | Average of the lowest | Adjustment |
|---|---|---|
| 1 or 2 | no Handicap Index yet | |
| 3 | 1 | −2.0 |
| 4 | 1 | −1.0 |
| 5 | 1 | 0 |
| 6 | 2 | −1.0 |
| 7 or 8 | 2 | 0 |
| 9 to 11 | 3 | 0 |
| 12 to 14 | 4 | 0 |
| 15 or 16 | 5 | 0 |
| 17 or 18 | 6 | 0 |
| 19 | 7 | 0 |
| 20 | 8 | 0 |

Take the average of the lowest ones, add the adjustment, round to the nearest tenth, halves up. The Handicap Index is never above 54.0.

**Exceptional score.** If a round's differential is 7.0 or more below the Handicap Index in effect before that round, every one of the most recent 20 differentials, the new one included, is reduced by 1.0 for working out the index; by 2.0 if it was 10.0 or more below. The reduction stays with those rounds, and reductions from two exceptional scores add up. A round with no index before it is never exceptional.

## Output format

End the reply with the answer between `<answer>` and `</answer>`, each on a line of its own. Inside, one line per counting round among the most recent 20, oldest first, giving its date as `YYYY-MM-DD`, a colon and its differential with one decimal, as calculated, before any exceptional score reduction; then the Handicap Index after the latest round, with one decimal (or `none` if there isn't one yet):

```
<answer>
2026-03-07: 19.8
2026-03-14: 23.6
2026-03-28: 12.6
Handicap Index: 10.6
</answer>
```

Nothing else goes inside the answer block.
