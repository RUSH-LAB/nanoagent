---
name: find-concept-gaps
description: Finds research gaps, pairs of frequent and semantically similar concepts rarely studied together, within one cost budget. Use when asked to identify missing research connections.
---

# Find concept gaps

## Job

Find the research gaps of a corpus: pairs of distinct concepts that are each well studied, close in meaning, and rarely studied together. You are given the task values (dataset, min_papers, threshold, max_jaccard, cost budget, min_recall), the MinHash hash rows, and every concept with its integer embedding and the papers that mention it. Make every decision exactly, with integers and fractions, never floating point. A shell or Python helps.

## Exact rules

- **Frequent**: a concept is frequent when at least min_papers papers mention it.
- **Similar**: two embeddings with dot product `d` and squared lengths `n_u` and `n_v` are similar when `d ≥ 0` and `d² ≥ threshold² · n_u · n_v`.
- **Nested**: normalize a concept name by lowercasing it, turning every character outside `a-z` and `0-9` into a space, splitting it into tokens, and dropping a final `s` from each token longer than 3 characters that does not end in `ss`, `us` or `is`. Two concepts are nested when one's normalized tokens occur as a run of whole tokens inside the other's (such as `translation` inside `machine translation`).
- **Related pair**: two distinct frequent concepts that are similar and not nested. Name a pair `(a, b)` with `a` the name that sorts first in plain character order.
- **Gap**: a related pair whose Jaccard `|A ∩ B| / |A ∪ B|` of paper sets is at most max_jaccard.

## Costs

- `P` is the frequent concepts' postings: the sum, over frequent concepts, of how many papers mention each.
- Building signatures of `rows` rows costs `⌈rows · P / 1000⌉`.
- An exact check of a related pair costs `|A| + |B|`, which equals its intersection size plus its union size.
- Signatures and exact checks together must stay within the cost budget.

## Procedure (follow it exactly)

1. **Build one signature** with every hash row you are given, so its row count is the number of hash rows. Hash row `(a, b)` maps paper number `x` to `(a · x + b) mod p`, and a concept's value for that row is the least such value over its papers. A related pair's matching rows are the rows where its two concepts' values are equal. Its signature id is `<dataset>-r<rows>`, and it is charged its build cost.
2. **Rank** every related pair by matching rows, fewest first, ties by `(a, b)` in plain character order. Ranks start at 1.
3. **Check once**: make a single exact check from rank 1 with the largest count whose total check cost fits in what the signature left of the budget (at most every related pair). Measure each pair's intersection and union; the gaps are those with Jaccard at most max_jaccard.
4. **Submit** every gap that check found, each once, and no other pair.

## Files

Write three files in the current directory. Here `<key>` is `<dataset>-m<min_papers>-t<threshold>-j<max_jaccard>-b<cost_budget>`, with threshold and max_jaccard written by value to exactly three decimal places (0.8 becomes `0.800`).

**`candidates/<key>/<signature id>.json`**, the ranking, a JSON object:

- `signature_id` (text): the signature id
- `dataset` (text): the dataset name
- `rows` (whole number): the signature's row count
- `min_papers` (whole number)
- `threshold` (text): the threshold exactly as the user wrote it
- `pairs` (list): every related pair in rank order, each a list `[<matching rows>, <a>, <b>, <exact check cost>]`

**`ledgers/<key>.json`**, the record of spending, a JSON object:

- `dataset` (text), `min_papers` (whole number)
- `threshold` and `max_jaccard` (text): exactly as the user wrote them
- `cost_budget` (whole number)
- `frequent_postings` (whole number): `P`
- `signatures` (list): one object per build, with `signature_id` (text), `rows` (whole number) and `charged` (whole number)
- `checks` (list): one object per exact check, with `signature_id` (text), `start_rank` (whole number), `count` (whole number), `checked` (the pairs it measured, in rank order, each a list `[<a>, <b>]`), `skipped` (whole number: pairs in its range measured by an earlier check, here 0), `charged` (whole number: its total check cost) and `gaps` (the gaps it found, in rank order, each an object with `a`, `b`, `intersection` and `union`, the last two whole numbers)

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

- `pairs` (list): every gap the check found, each once
  - `a` (text): The pair's first concept, the one that sorts first
  - `b` (text): The pair's second concept, the one that sorts second

List `pairs` sorted by `a`, A to Z (plain character order, as Python's sorted() gives).
