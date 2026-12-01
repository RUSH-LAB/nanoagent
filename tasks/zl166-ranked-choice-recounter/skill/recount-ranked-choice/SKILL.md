---
name: recount-ranked-choice
description: Computes instant-runoff rounds and the winner from ranked-choice ballots. Use it when asked to recount a ranked-choice election.
---

# Recount ranked choice

## Job
Determine every instant-runoff round and the winner from the ranked-choice ballots in the case data. Work from the data in the message; use a shell or Python if that helps.

## Ballots and candidates
- The case gives the complete set of candidate ids.
- Each ballot has a ranked list of candidates, from most preferred to least preferred.
- A ballot may rank only some candidates; unranked candidates are never considered.
- A ballot may have an empty ranked list.

## Counting a round
1. Remaining candidates are those not yet eliminated.
2. Sort the remaining candidate ids lexicographically, as text, to set the round's order.
3. Count each ballot for the first candidate in its ranked list who is still remaining.
4. If no candidate in the ballot's ranked list is still remaining, that ballot is exhausted.
5. Continuing ballots are the total number of ballots minus the number of exhausted ballots.

## Winner and elimination
- A candidate wins by receiving a strict majority of continuing ballots: more than half.
- If a candidate has a strict majority, that candidate wins and no one is eliminated in that round.
- If no candidate has a strict majority and more than one candidate remains, eliminate the remaining candidate with the fewest votes.
- If several candidates tie for fewest votes, eliminate the tied candidate with the lexicographically greatest candidate id.
- Then continue to the next round.
- If only one candidate remains, that candidate wins, even without a strict majority.
- All counts are exact; do not round.

## Audit trail
- Keep the rounds in the order they occur.
- For each round, keep the vote counts aligned with the sorted remaining candidates.
- The winning round has no eliminated candidate; each earlier round has exactly one eliminated candidate.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "rounds": [
    {
      "active": [
        "<string>"
      ],
      "tallies": [
        <a whole number: integer>
      ],
      "exhausted": <a whole number: ballots with no active ranked candidate>,
      "eliminated": "<eliminated candidate, or empty when this round elects the winner>"
    }
  ],
  "winner": "<candidate winning a strict majority or the last active candidate>"
}
```

Its fields:

- `rounds` (list): Complete instant-runoff audit trail
  - `active` (list): Active candidates in sorted order before elimination
  - `tallies` (list): First-active-preference votes aligned with active
  - `exhausted` (whole number): Ballots with no active ranked candidate
  - `eliminated` (text): Eliminated candidate, or empty when this round elects the winner
- `winner` (text): Candidate winning a strict majority or the last active candidate

If the task cannot be done for the case you are given (for example, a ballot ranks a candidate who is not in the list), write `{"refused": "<why>"}` to `answer.json` instead.
