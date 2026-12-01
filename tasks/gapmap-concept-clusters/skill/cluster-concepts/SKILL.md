---
name: cluster-concepts
description: Clusters graph concepts by similarity edges above a threshold, forming connected components. Use when grouping items into sets.
---

# Cluster concepts

## Task

Given a set of concepts and similarity scores between pairs, group the concepts into clusters following the rules below.

## Edge criteria

- Keep an edge if its score is **greater than or equal to** the threshold (inclusive). A score exactly equal to the threshold is kept.
- Ignore any self-loop (an edge from a concept to itself), whatever its score.
- If the same pair of concepts appears more than once, in either direction, that pair is linked as long as **any** of its listings has a kept score.

## Cluster formation

- Clusters are the connected components of the kept edges. Linking is transitive: if concept A links to B and B links to C, then A, B, and C are in the same cluster, even without a direct kept edge between A and C.
- A concept with no kept edge to any other concept is a cluster of its own.
- Every concept must appear in exactly one cluster.

## Sorting and naming

- For each cluster, sort its members in ascending order using Python's default string ordering (standard lexicographic order).
- The cluster's name is its first (smallest) member.
- Sort the list of all clusters by their name ascending.

## Output

Report the dataset identifier and the threshold exactly as given. Then list every cluster, including singletons, with each cluster's name and its sorted members.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "dataset": "<one of small, standard, edge-cases>",
  "threshold": <a whole number: the task's threshold, copied unchanged>,
  "clusters": [
    {
      "name": "<the cluster's first member, its alphabetically smallest>",
      "members": [
        "<a concept>"
      ]
    }
  ]
}
```

Its fields:

- `dataset` (one of `small`, `standard`, `edge-cases`): The task's dataset, copied unchanged
- `threshold` (whole number): The task's threshold, copied unchanged
- `clusters` (list): Every cluster, singletons included, sorted by name ascending
  - `name` (text): The cluster's first member, its alphabetically smallest
  - `members` (list): The cluster's concepts, unique and sorted ascending; at least one
