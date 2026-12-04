---
name: find-frequent-pairs
description: Finds all frequent concept pairs in a corpus within memory and query budgets. Use it when asked which pairs of concepts appear together in enough papers.
---

# Find frequent pairs

## Goal

Find every pair of concepts that appears together in at least `min_count` papers, using a Count-Min Sketch within the memory budget to propose candidates and exact counting within the query budget to confirm them. You are given the dataset name, `min_count`, `memory_budget`, `query_budget`, `min_recall`, the concepts in index order, the papers with their concepts, the prime `p` and the hash rows. Work with exact integers. A shell or Python helps.

## The pair stream

- Each paper contributes every pair of its distinct concepts once: a concept a paper lists twice counts once.
- Leave out nested pairs, where one concept's phrase lies inside the other's as whole tokens (such as `machine translation` and `neural machine translation`). Normalize a phrase by lowercasing it, turning every character outside `a-z` and `0-9` into a space, and dropping a final `s` from tokens longer than 3 characters that do not end in `ss`, `us` or `is`.
- A pair's exact count is the number of papers that contribute it. A pair qualifies when its exact count is at least `min_count`.
- Name a pair `(a, b)` with `a` the concept name that sorts first in plain character order.

## Sketches

- A sketch has a `width` and a `depth` (1 up to the number of hash rows) and uses the first `depth` hash rows. Its id is `<dataset>-w<width>-d<depth>`.
- For concept indices `i < j` and `V` concepts, a pair's key is `x = i · V + j`. Hash row `(a, b)` sends it to counter `((a · x + b) mod p) mod width` of that row.
- Every pair occurrence of the stream adds 1 to its counter in each row. A pair's estimate is the least of its `depth` counters; it is never below its exact count.
- The candidates are the stream's pairs estimated at `min_count` or more, ranked by estimate, highest first, ties by `(a, b)`. Ranks start at 1.
- A sketch is charged `width × depth` counters the first time it is built and 0 if it was built before. All sketches together must stay within `memory_budget`.

## Exact counting

- Count a range of ranks of one sketch's candidates exactly, starting from a `start_rank` and covering `count` ranks.
- A pair any earlier count already counted is skipped, not counted again.
- The distinct pairs counted over all counts must stay within `query_budget`.
- Every counted pair whose exact count is at least `min_count` is returned as qualifying, with its exact count.

## Answer rule

Submit every pair a count returned as qualifying, each once, and no other pair. The share of all qualifying pairs you submit must be at least `min_recall`. If no count returned a qualifying pair, submit an empty list.

## Files

Write three files in the current directory. Here `<instance>` is `<dataset>-k<min_count>-m<memory_budget>-q<query_budget>`.

**`candidates/<instance>/<sketch id>.json`**, one per sketch, a JSON object:

- `sketch_id` (text), `dataset` (text), `width`, `depth` and `min_count` (whole numbers)
- `candidates` (list): the candidates in rank order, each a list `[<a>, <b>, <estimate>]`

**`ledgers/<instance>.json`**, the record of every sketch and count, a JSON object:

- `dataset` (text), `min_count`, `memory_budget` and `query_budget` (whole numbers)
- `sketches` (list): one object per build, in order, with `sketch_id` (text), `width`, `depth` and `charged` (whole numbers)
- `counts` (list): one object per exact count, in order, with `sketch_id` (text), `start_rank` (whole number), `count` (whole number: ranks covered), `counted` (the pairs it newly counted, in rank order, each a list `[<a>, <b>]`), `skipped` (whole number: pairs in the range counted before) and `qualifying` (the newly counted pairs that qualify, each an object with `a`, `b` and `count`, the exact count as a whole number)

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "pairs": [
    {
      "a": "<the pair's first concept, the one that sorts first>",
      "b": "<the pair's second concept, the one that sorts second>"
    }
  ]
}
```

Its fields:

- `pairs` (list): every qualifying pair a count returned, each once
  - `a` (text): The pair's first concept, the one that sorts first
  - `b` (text): The pair's second concept, the one that sorts second

List `pairs` sorted by `a`, A to Z (plain character order, as Python's sorted() gives).
