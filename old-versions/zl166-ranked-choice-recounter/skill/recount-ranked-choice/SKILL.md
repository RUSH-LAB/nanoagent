---
name: recount-ranked-choice
description: Recount a single-winner ranked-choice (instant-runoff) election from its ballots and report the winner and the elimination order.
---

# Recount a ranked-choice election

Every ballot ranks some or all of the candidates, most preferred first. A ballot may rank only a few candidates, or none.

## Each round

1. Count every ballot for the highest-ranked candidate on it who is still in the race.
2. A ballot with no candidate still in the race is exhausted and no longer counts.
3. If a candidate has more than half of the ballots that still count (a strict majority), that candidate wins and the count stops.
4. If only one candidate is left, that candidate wins, majority or not.
5. Otherwise the candidate with the fewest votes is eliminated. On a tie for fewest, eliminate the tied candidate whose name comes **last** in A to Z order. Then start the next round.

Count exactly; there is no rounding. Note that the majority is of the ballots still counting in that round, not of all ballots cast.

## The reply

Explain the rounds briefly if useful, then end the reply with these two lines, writing names exactly as the ballots do:

```
Eliminated: first-out, second-out, third-out
Winner: name
```

The eliminated candidates go in the order they were eliminated, comma-separated; write `Eliminated: none` when someone wins in the first round.
