---
name: find-similar-pairs
description: Finds all keyword pairs at or above a cosine similarity threshold within a scoring budget. Use when given keyword vectors and asked which pairs qualify.
---

# Find similar pairs

## Goal

- The message gives a set of keywords, their integer vectors, the number of LSH hyperplanes available when LSH is needed, a similarity threshold, a scoring budget, and a required recall proportion.
- Find every pair of keywords whose cosine similarity is at least the threshold.
- Score at most the budget's number of distinct pairs.
- Submit every qualifying pair you find, and no pair that does not qualify.

## Similarity rule

For each keyword pair `(a, b)`, compute exactly using integer arithmetic:

- `dot` = sum over positions of `a[i] * b[i]`
- `norm_a` = sum over positions of `a[i] * a[i]`
- `norm_b` = sum over positions of `b[i] * b[i]`

The pair qualifies only when:

- `dot >= 0`, and
- the squared cosine similarity is at least the squared threshold.

Express the threshold as an exact fraction and test with integers. Do not round.

## Pair ordering and uniqueness

- Put each pair's keywords in ascending lexicographic order by their exact text.
- The keyword that sorts first is the first member.
- Submit each unordered pair only once.
- If a pair must be considered again, reuse the previously computed exact result.

## Scoring budget

- Scoring a pair means computing its exact `dot`, `norm_a`, and `norm_b` and checking the qualifying rule.
- Each distinct pair scored consumes one unit of the budget.
- Do not charge a pair to the budget twice.
- If the total number of possible pairs is no more than the budget, score every pair and submit every qualifying pair.
- If the total number of possible pairs is greater than the budget, use LSH to choose candidate pairs.

## Candidate selection with LSH

- Use at most the stated number of hyperplanes.
- Each hyperplane gives each keyword one sign bit.
- Choose a number of bits per band and a number of bands; their product must not exceed the hyperplanes.
- Break each keyword's bits into consecutive bands of that size.
- A pair is a candidate when both keywords have the same bits in at least one band.
- More bits per band makes each band stricter, giving fewer and more similar candidates.
- More bands gives similar pairs more chances to match, giving more candidates.
- Rank candidate pairs by how many bands they share, most first.
- Score candidates in that rank order.
- Try other band choices while budget remains.
- Already scored pairs are skipped at no cost.
- If the next candidate range would exceed the remaining budget, score only the highest-ranked pairs that fit.

## Required recall

- The task states the required proportion of all qualifying pairs that the answer must contain.
- If the required proportion is all qualifying pairs, every qualifying pair must be submitted.
- Otherwise, submit at least enough qualifying pairs to reach the required proportion; still submit all qualifying pairs you actually scored.
- If no scored pair qualifies, submit an empty list.

## Ledger file

Alongside `answer.json`, create a JSON ledger file at:

`ledgers/<dataset>-<threshold-to-three-decimal-places>-<budget>.json`

- Use the dataset name exactly as given.
- Use the threshold as a decimal with exactly three digits after the decimal point in the filename.
- Use the budget as an integer.
- Create the `ledgers` directory if it does not exist.

The ledger JSON object has exactly these keys:

- `dataset`: the dataset name, as a string.
- `threshold`: the threshold exactly as provided in the task, as a string.
- `budget`: the scoring budget, as an integer.
- `calls`: a list of call objects.

Each call object has exactly these keys:

- `run_id`: a string identifying that scoring run.
- `start_rank`: the rank where that run's scoring started, as an integer.
- `count`: the number of pairs in that call's `scored` list.
- `scored`: a list of pairs scored in that call, each as `[a, b]` in lexicographic order.
- `skipped`: the number of already-scored pairs skipped in that call, as an integer.
- `qualifying`: a list of objects for the pairs in `scored` that qualify and are submitted.

Each qualifying object has exactly these keys:

- `a`: the first keyword.
- `b`: the second keyword.
- `dot`: the exact integer dot product.
- `norm_a`: the exact integer norm of the first vector.
- `norm_b`: the exact integer norm of the second vector.

The total number of distinct pairs appearing in `scored`, across all calls, must not exceed the budget. Every pair submitted as qualifying must appear in some call's `qualifying` list.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "pairs": [
    {
      "a": "<the pair's first keyword, the one that sorts first>",
      "b": "<the pair's second keyword, the one that sorts second>"
    }
  ]
}
```

Its fields:

- `pairs` (list)
  - `a` (text): The pair's first keyword, the one that sorts first
  - `b` (text): The pair's second keyword, the one that sorts second
