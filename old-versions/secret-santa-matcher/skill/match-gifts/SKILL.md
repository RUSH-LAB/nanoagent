---
name: match-gifts
description: Finds a valid gift exchange assignment respecting exclusions and the loop rule. Use when given people, allowed receivers, and whether one loop is required.
---

# Match gifts

## Job

Determine who gives to whom in a gift exchange. Every person gives exactly one gift and receives exactly one gift. Use the allowed list for each person as the only people they may give to. Respect the loop rule stated in the case: either one single cycle through everyone, or any collection of smaller cycles.

## Rules

- Every person appears exactly once as a person giving and exactly once as a person receiving.
- No person may give to themselves.
- A person may only give to someone on that person’s allowed list.
- For a single-cycle exchange, following who gives to whom must visit everyone exactly once and return to the starting person. Smaller loops are invalid. With two people, one giving to the other and the other giving back is one valid loop.
- For an “any” exchange, smaller loops are fine.

## Finding the assignment

- You may use a shell, Python, or any other tools you like.
- Model it as a directed graph: draw an edge from each person to each allowed receiver.
- For an “any” exchange, find a permutation where no one is assigned to themselves and every assignment is allowed.
- For a single-cycle exchange, find one Hamiltonian cycle in that directed graph.
- A useful approach is to start with the people who have the fewest allowed receivers. For a single cycle, build a chain by adding allowed receivers not yet used, and check that the last person can give back to the first.
- Any valid assignment is acceptable, so you do not need to prefer one over another.

## Impossible cases

Only answer impossible when no valid assignment exists. This is certainly true when:

- Some person has no allowed receiver.
- Some person is not on anyone’s allowed list.
- For any exchange: for some group of people giving, the total number of distinct people they may give to is smaller than the size of that group.
- For a single-cycle exchange: no single loop through everyone exists, even if separate smaller loops are possible.

If you find a valid assignment, that is the correct answer. If you have proved none exists, answer impossible.

## Final verification

Before finalizing, check that:

- Every person appears exactly once as someone giving.
- Every person appears exactly once as someone receiving.
- No one gives to themselves.
- Every assignment is allowed by the given allowed lists.
- The required loop rule is satisfied.

Then provide the completed assignment, or state that it is impossible.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "status": "<one of assigned, impossible>",
  "pairs": [
    {
      "giver": "<string>",
      "receiver": "<string>"
    }
  ]
}
```

Its fields:

- `status` (one of `assigned`, `impossible`): `assigned` when you give a valid assignment, `impossible` only when none exists
- `pairs` (list): The assignment, one pair per person; empty when the status is impossible
  - `giver` (text)
  - `receiver` (text)

List `pairs` sorted by `giver`, A to Z (plain character order, as Python's sorted() gives).
