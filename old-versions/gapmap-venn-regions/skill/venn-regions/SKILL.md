---
name: venn-regions
description: Classifies papers into a Venn diagram region for three given concepts, using exact string matching. Use to spot research gaps.
---

# Venn regions

## Goal

Place every paper that mentions at least one of the three given concepts into exactly one region of a three-concept Venn diagram, based on which of the concepts it contains. This reveals a research gap as an empty or sparse region.

## Input

The task message provides:
- a dataset identifier,
- three concept strings (call them A, B, C in the order given),
- a list of papers, each with an exact list of concept strings.

## Rules

### Exact concept matching
- A paper is considered to have a concept only if that exact string appears in its concept list.
- No substring or partial matching is allowed; the strings must match completely.
- Matching is case‑sensitive.

### Region assignment
For each paper that has at least one of A, B, C, assign it to exactly one region:
- only A → the region for papers with only the first concept.
- only B → the region for papers with only the second concept.
- only C → the region for papers with only the third concept.
- A and B but not C → the region for papers with the first and second concepts but not the third.
- A and C but not B → the region for papers with the first and third concepts but not the second.
- B and C but not A → the region for papers with the second and third concepts but not the first.
- all three → the region for papers with all three concepts.

Papers that contain none of A, B, C are placed in no region.

The regions are ordered according to the given order of the concepts; do not reorder them.

### Sorting
- Within each region, list paper identifiers in ascending lexicographic order using Python's default string ordering (e.g., '10' comes before '2').
- Each paper appears at most once in a region.
- An empty region is represented as an empty list.

## Output requirements

- Copy the dataset identifier and the three concept strings exactly as given.
- Provide the seven region lists (each containing paper identifiers sorted as above) in the prescribed order.
- Do not include papers that have none of the three concepts.

## Process

You may use any available tools (shell, Python, etc.) to compute the assignments. The computation is deterministic; every case is answerable.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "dataset": "<one of small, standard, edge-cases>",
  "a": "<the task's a, copied unchanged>",
  "b": "<the task's b, copied unchanged>",
  "c": "<the task's c, copied unchanged>",
  "regions": {
    "a_only": [
      "<string>"
    ],
    "b_only": [
      "<string>"
    ],
    "c_only": [
      "<string>"
    ],
    "ab_only": [
      "<string>"
    ],
    "ac_only": [
      "<string>"
    ],
    "bc_only": [
      "<string>"
    ],
    "abc": [
      "<string>"
    ]
  }
}
```

Its fields:

- `dataset` (one of `small`, `standard`, `edge-cases`): The task's dataset, copied unchanged
- `a` (text): The task's a, copied unchanged
- `b` (text): The task's b, copied unchanged
- `c` (text): The task's c, copied unchanged
- `regions` (object): The 7 exclusive regions of the Venn diagram of a, b and c, as given
  - `a_only` (list): Papers with a but neither b nor c, unique and sorted ascending in Python's default string order (P10 before P2)
  - `b_only` (list): Papers with b but neither a nor c, unique and sorted ascending in Python's default string order (P10 before P2)
  - `c_only` (list): Papers with c but neither a nor b, unique and sorted ascending in Python's default string order (P10 before P2)
  - `ab_only` (list): Papers with a and b but not c, unique and sorted ascending in Python's default string order (P10 before P2)
  - `ac_only` (list): Papers with a and c but not b, unique and sorted ascending in Python's default string order (P10 before P2)
  - `bc_only` (list): Papers with b and c but not a, unique and sorted ascending in Python's default string order (P10 before P2)
  - `abc` (list): Papers with all three, unique and sorted ascending in Python's default string order (P10 before P2)
