---
name: group-page-states
description: Groups page snapshots that differ only in ads, clocks, and session ids into page states. Use it when snapshots must be grouped by page state.
---

# Group page states

## Goal

Group the given page snapshots into page states based on the similarity information provided in the message.

## Input

The message contains a complete list of all snapshots, the Hamming distance between every pair of snapshots, and a threshold. The number of snapshots is small (no more than a handful). You may compute the result by hand or with your own tools (e.g., a shell or Python).

## Rules

- Two snapshots are linked when the Hamming distance between them is at most the threshold.
- A page state is a connected component formed by these links: snapshots belong to the same page state if they are linked directly or through a chain of linked snapshots.
- Every snapshot must appear in exactly one page state.
- A snapshot that is linked to no other snapshot forms a page state by itself.
- Use only the Hamming distance values given in the message; do not infer links from any other information.

## Procedure

1. Read the threshold from the message.
2. For each pair of snapshots, check whether the given Hamming distance is less than or equal to the threshold. If so, mark them as linked.
3. Pick an ungrouped snapshot and follow all links to collect the full page state.
4. Repeat until every snapshot is in exactly one page state.
5. Verify that no snapshot was missed and none appears twice.

## Output conventions

Write the page states in one fixed order:

- Within each page state, list the snapshot ids sorted A to Z (so `s02` before `s10`).
- List the page states sorted by their first snapshot id, A to Z.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "groups": [
    [
      "<a snapshot id, exactly as the message writes it>"
    ]
  ]
}
```

Its fields:

- `groups` (list): The page states, each a list of snapshot ids, in the order above
