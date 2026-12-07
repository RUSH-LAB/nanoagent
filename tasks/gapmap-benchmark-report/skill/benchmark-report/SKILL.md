---
name: benchmark-report
description: Summarize a benchmark log of the LSH pipeline against the naive all-pairs baseline per corpus size, with lower medians, speedup and whether LSH wins.
---

# Benchmark report

The benchmark harness writes `results.csv`, one row per run: `run_id`, `method` (`naive` or `lsh`), `corpus_size`, `status` (`ok` or `failed`), `wall_ms` (processing time in milliseconds), `peak_mb` (peak memory in megabytes) and `tokens`. The person also says how many successful runs a method needs at a size before its numbers count (the minimum).

## Rules

- **Ok runs only.** Only runs with status `ok` count, for medians and for run counts. A failed run's numbers never count.
- **Groups.** Group the ok runs by corpus size and method. A group's run count is its number of ok runs, possibly 0. A group is sufficient when its run count is at least the minimum.
- **Lower median.** For a sufficient group, take each of the three metrics separately: sort that metric's values ascending and take the value at index `(n - 1) // 2`, where `n` is the run count. With an even count this is the lower of the two middle values, not their average; the three medians may come from different runs. An insufficient group has no medians, but its run count is still reported.
- **Speedup.** Only when both methods are sufficient: `(200 * naive + lsh) // (2 * lsh)` in integers, with `naive` and `lsh` the two median processing times. This is `100 * naive / lsh` rounded half up; below 100 means LSH was slower.
- **LSH wins** only when both methods are sufficient and LSH's median is strictly lower than naive's on all three metrics. A tie on any metric is not a win.
- **Rows.** One row per corpus size that appears anywhere in the log, failed runs included, in ascending order of size.

## Output format

Explain briefly what the summary shows, then end the reply with the answer between `<answer>` and `</answer>`, each on a line of its own, holding one line per corpus size, in ascending order:

```
<size> | naive <runs> <wall_ms> <peak_mb> <tokens> | lsh <runs> <wall_ms> <peak_mb> <tokens> | <speedup>% | <yes or no>
```

`<runs>` is the method's ok-run count at that size and the next three are its lower medians; each median is `-` when the group is insufficient. The speedup is `-` when it is not computed (and then has no `%`). The last field says whether LSH wins. For example:

```
<answer>
500 | naive 3 1840 412 9100 | lsh 3 620 300 7000 | 297% | yes
1000 | naive 1 - - - | lsh 2 1250 450 13900 | - | no
</answer>
```
