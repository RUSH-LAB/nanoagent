---
name: balance-batches
description: Computes an optimal partition of weighted items into a fixed number of non-empty batches, minimizing the maximum batch load, with tie-breaking. Use for fair grouping or load balancing.
---

# Balance batches

## Objective
- Partition all given items into exactly the required number of batches.
- Each batch must contain at least one item, and every item must appear in exactly one batch.
- For each batch, calculate its load as the sum of the weights of its items.
- Find a partition that makes the greatest batch load (the maximum load) as small as possible.

## Input
- You are given a list of items, each with an identifier and a weight (a whole number).
- You are given a required number of batches (call it `B`). This is the exact number of non-empty batches to produce.

## Constraints
- Every item must be used.
- No batch may be empty.
- The number of batches must be between 1 and the number of items, inclusive. If `B` is larger than the number of items, no valid partition exists.

## Tie‑breaking (canonical form)
- If multiple partitions achieve the same minimal maximum load, choose the one whose canonical form is smallest.
- To build the canonical form:
  1. Sort the item identifiers inside each batch in ascending order (identifiers are compared as text, character by character).
  2. Sort the batches themselves by comparing their sorted identifier lists element‑by‑element (like dictionary order, but for lists of identifiers). The batch list that is lexicographically smallest comes first.
  3. The canonical partition is the list of batches (in that order) that is smallest among all optimal partitions.
- The `batches` result must be exactly this canonical form.

## Infeasibility
- If no valid partition exists (i.e., `B` is greater than the number of items, or you are otherwise unable to meet the non‑empty and all‑used constraints), report the status as infeasible.
- In that case, the batches list and loads list are empty, and the maximum load is zero.

## Computing the answer
- You may use any method you like (exhaustive search, dynamic programming, heuristics with verification) to find a partition with the smallest possible maximum load.
- Because the problem is small (the number of items is typically limited), a complete enumeration of all ways to split items into exactly `B` non‑empty groups is acceptable and guarantees correctness.
- For each candidate partition,:
  - Compute each batch’s load (sum of weights).
  - Find the maximum load.
  - Keep the partition with the lowest maximum load.
  - Among partitions with the same lowest maximum load, apply the canonical‑form tie‑breaker described above.
- The final answer must include:
  - The canonical list of batches (each batch as a list of item identifiers, sorted).
  - The list of corresponding loads, in the same order as the batches.
  - The maximum load (the greatest load in that list).
  - The status (`solved` or `infeasible`).

## Notes
- All weights are whole numbers, so loads and the maximum load are integers.
- If there is exactly one batch, it simply contains all items; the maximum load is the total weight.
- If there is exactly one item per batch, the loads are just the individual weights, and the maximum load is the largest weight; the canonical form orders the batches by the item identifiers.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "status": "<one of solved, infeasible>",
  "batches": [
    [
      "<string>"
    ]
  ],
  "loads": [
    <a whole number: integer>
  ],
  "max_load": <a whole number: the greatest batch load, or zero when infeasible>
}
```

Its fields:

- `status` (one of `solved`, `infeasible`): Whether a valid partition exists
- `batches` (list): Canonical batches
- `loads` (list): Each canonical batch's total weight
- `max_load` (whole number): The greatest batch load, or zero when infeasible

If the task cannot be done for the case you are given (for example, the day or window has not ended, the market was closed, or no data covers it), write `{"refused": "<why>"}` to `answer.json` instead.
