---
name: tonylexfi-budget-portfolio
description: Maximizes value of a verified source portfolio within budget, count, and coverage requirements. Use when asked to pick the best sources under constraints.
---

# Tonylexfi budget portfolio

## Task Overview

You are given a case description with a budget, a maximum number of sources, a set of required coverage targets, and a list of candidate sources. Each candidate has an identifier, a cost, a value, a list of targets it covers, and a verified flag. Your job is to select a subset of the verified candidates that satisfies all constraints and is optimal according to the criteria below.

## Input Data

- **Budget**: a non‑negative whole number.
- **Maximum number of sources**: a positive whole number.
- **Required targets**: a list of target names that must all be covered by the selected sources.
- **Candidates**: each has:
  - an **id** (unique text),
  - a **cost** (non‑negative whole number),
  - a **value** (non‑negative whole number),
  - a list of **targets** it covers,
  - a **verified** flag (boolean, true or false).

All numbers are integers; no rounding or truncation is needed.

## Selection Rules

1. **Eligibility**: Only candidates whose verified flag is `true` may be selected. Ignore any candidate that is not verified.  
2. **Constraints** – the chosen subset must satisfy all of the following:
   - Total cost (sum of costs of all selected candidates) is **less than or equal** to the given budget.
   - The number of selected candidates is **less than or equal** to the given maximum number of sources.
   - The union of the targets of the selected candidates **contains every** required target.
3. **Optimization** – among all subsets meeting the constraints above, choose the one that:
   - Has the **greatest** total value (sum of values of selected candidates).  
   - If two or more subsets have the same total value, choose the one with the **smallest** total cost.  
   - If still tied, choose the subset whose **sorted list of ids** (in ascending lexicographic order) is the **lexicographically smallest**. That is, compare the lists from the first element; the one with a smaller element at the first difference wins.

## Feasibility Check

If no subset of verified candidates satisfies all constraints (budget, count, and coverage), then no feasible solution exists. In that case you must return an empty list of rows, mark the solution as infeasible, and set both totals to zero.

## Output File

Write a file named `result.json` in your working directory. This file must be a JSON object with exactly the following keys:

- `rows`: an array of objects, each with a single key `source_id` whose value is the id of a selected candidate. The array must be sorted by `source_id` in ascending lexicographic order. If the problem is infeasible, this array must be empty.
- `feasible`: a boolean – `true` when a valid subset was found, `false` otherwise.
- `total_cost`: an integer – the sum of costs of the selected candidates; `0` if infeasible.
- `total_value`: an integer – the sum of values of the selected candidates; `0` if infeasible.

Use integers for the totals and booleans for `feasible`. Do **not** add any extra keys.

## How to Solve

You may use any tools available to you (shell, Python, etc.) to compute the answer. Since the number of candidates is typically small, you can enumerate all subsets of the verified candidates, filter out those that violate the constraints, and then apply the optimisation criteria. If the count is large, consider a more efficient algorithm (e.g., dynamic programming or branch‑and‑bound), but correctness and exactness are essential.

After computing the chosen subset, write the `result.json` file as described above. Always ensure the list of `source_id` values is sorted before writing.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "path": "<the path of the file you wrote besides answer.json, relative to your working directory, such as reports/x.json (never absolute)>",
  "count": <a whole number: number of answer rows written>
}
```

Its fields:

- `path` (text): Must be result.json in your working directory
- `count` (whole number): Number of answer rows written
