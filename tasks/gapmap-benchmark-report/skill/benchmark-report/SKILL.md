---
name: benchmark-report
description: Summarizes an LSH vs naive all-pairs benchmark log into per-corpus-size median metrics, speedup, and whether LSH wins. Use when asked to report which method wins.
---

# Benchmark report

## Input

You are given benchmark runs. Each run has a method (`naive` or `lsh`), a corpus size, a status (`ok` or failed), and three measured quantities: processing time, peak memory, and token count. You are also given a dataset identifier and a minimum number of runs required for a group to be summarized.

Every case can be answered from the provided data.

## Successful runs and grouping

- Only runs with status `ok` count for medians and run counts.
- Ignore failed runs entirely for those purposes.
- Group the ok runs by corpus size and by method.
- For each group, the run count is the number of ok runs in it; this may be 0.
- A group is sufficient if its run count is at least the minimum number of runs given for the case.

## Medians

- For a sufficient group, compute the lower median for each of the three metrics separately:
  - Sort that metric’s ok values ascending.
  - Take the value at index `(n - 1) // 2`, where `n` is the group’s run count.
  - Sort each metric independently; the three medians may come from different runs.
- For an insufficient group, all three medians are null. The run count is still reported.

## Speedup

- Compute speedup only when both methods have a median processing time.
- Let `naive` be the naive median processing time and `lsh` be the LSH median processing time.
- Speedup is `(200 * naive + lsh) // (2 * lsh)`, using integer arithmetic. This equals `100 * naive / lsh` rounded half up.
- If either group is insufficient, speedup is null.
- A speedup below 100 means LSH was slower.

## Win condition

- `lsh_wins` is true only if both groups are sufficient and the LSH median is strictly lower than the naive median on all three metrics.
- A tie on any metric makes `lsh_wins` false.
- If either group is insufficient, `lsh_wins` is false.

## Rows and submission

- Produce one row per corpus size that appears anywhere in the log, failed runs included.
- Sort rows by corpus size ascending.
- Copy the dataset identifier and the minimum required number of runs unchanged from the input.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value.

```json
{
  "dataset": "<one of small, standard, edge-cases>",
  "min_runs": "<a whole number, not text: the task's min_runs, copied unchanged>",
  "rows": [
    {
      "corpus_size": "<a whole number, not text: a corpus size that appears in the log>",
      "naive": {
        "runs": "<a whole number, not text: the number of ok runs of this method at this corpus size, possibly 0>",
        "wall_ms": "<a whole number, not text: the lower median of the group's ok runs (each metric sorted on its own), or null when the group has fewer than min_runs ok runs, or null>",
        "peak_mb": "<a whole number, not text: the lower median of the group's ok runs (each metric sorted on its own), or null when the group has fewer than min_runs ok runs, or null>",
        "tokens": "<a whole number, not text: the lower median of the group's ok runs (each metric sorted on its own), or null when the group has fewer than min_runs ok runs, or null>"
      },
      "lsh": {
        "runs": "<a whole number, not text: the number of ok runs of this method at this corpus size, possibly 0>",
        "wall_ms": "<a whole number, not text: the lower median of the group's ok runs (each metric sorted on its own), or null when the group has fewer than min_runs ok runs, or null>",
        "peak_mb": "<a whole number, not text: the lower median of the group's ok runs (each metric sorted on its own), or null when the group has fewer than min_runs ok runs, or null>",
        "tokens": "<a whole number, not text: the lower median of the group's ok runs (each metric sorted on its own), or null when the group has fewer than min_runs ok runs, or null>"
      },
      "speedup_pct": "<a whole number, not text: (200 * naive wall_ms + lsh wall_ms) // (2 * lsh wall_ms), or null unless both methods have medians, or null>",
      "lsh_wins": "<true or false, not text: true only if both methods have medians and lsh's is strictly lower on all three metrics>"
    }
  ]
}
```

Its fields:

- `dataset` (one of `small`, `standard`, `edge-cases`): The task's dataset, copied unchanged
- `min_runs` (whole number): The task's min_runs, copied unchanged
- `rows` (list): One row per corpus size in the log, sorted by corpus_size ascending
  - `corpus_size` (whole number): A corpus size that appears in the log
  - `naive` (object): The naive baseline's summary at this size
    - `runs` (whole number): The number of ok runs of this method at this corpus size, possibly 0
    - `wall_ms` (whole number or null): The lower median of the group's ok runs (each metric sorted on its own), or null when the group has fewer than min_runs ok runs
    - `peak_mb` (whole number or null): The lower median of the group's ok runs (each metric sorted on its own), or null when the group has fewer than min_runs ok runs
    - `tokens` (whole number or null): The lower median of the group's ok runs (each metric sorted on its own), or null when the group has fewer than min_runs ok runs
  - `lsh` (object): The LSH pipeline's summary at this size
    - `runs` (whole number): The number of ok runs of this method at this corpus size, possibly 0
    - `wall_ms` (whole number or null): The lower median of the group's ok runs (each metric sorted on its own), or null when the group has fewer than min_runs ok runs
    - `peak_mb` (whole number or null): The lower median of the group's ok runs (each metric sorted on its own), or null when the group has fewer than min_runs ok runs
    - `tokens` (whole number or null): The lower median of the group's ok runs (each metric sorted on its own), or null when the group has fewer than min_runs ok runs
  - `speedup_pct` (whole number or null): (200 * naive wall_ms + lsh wall_ms) // (2 * lsh wall_ms), or null unless both methods have medians
  - `lsh_wins` (true or false): True only if both methods have medians and lsh's is strictly lower on all three metrics
