---
name: recount-ranked-choice
description: Recount a single-winner ranked-choice (instant-runoff) election from its ballots and report the winner and the elimination order.
---

# Recount a ranked-choice election

Every ballot ranks some or all of the candidates, most preferred first. A ballot may rank only a few candidates.

## Each round

1. Count every ballot for the highest-ranked candidate on it who is still in the race.
2. A ballot with no candidate still in the race is exhausted and no longer counts.
3. If a candidate has more than half of the ballots that still count (a strict majority; exactly half is not
   enough), that candidate wins and the count stops. The majority is of the ballots still counting in that round,
   not of all ballots cast.
4. If only one candidate is left, that candidate wins.
5. Otherwise the candidate with the fewest votes is eliminated. On a tie for fewest, eliminate the tied candidate
   whose name comes **last** in A to Z order. Then start the next round.

Count exactly, with code if the ballots are many.

## Output format

Explain the rounds briefly, then end your reply with `<answer>` on a line of its own, these two lines, then
`</answer>` on a line of its own. Write names exactly as the ballots do, the eliminated ones in the order they went
out, separated by commas, or `none` when someone wins in the first round:

```
<answer>
Eliminated: first-out, second-out
Winner: name
</answer>
```
