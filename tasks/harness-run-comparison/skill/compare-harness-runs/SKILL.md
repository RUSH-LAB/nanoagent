---
name: compare-harness-runs
description: Compare agent harnesses from RUSH Lab benchmark run exports, per harness pass counts, mean tokens and time per case, and the change in input tokens against a baseline harness.
---

# Comparing harnesses from benchmark run exports

When we test changes to an agent harness, we queue the same benchmark with several harnesses and export what the
benchmark recorded, one `runs.json` per batch (often one per trial). The person gives you one or more of these
exports, says which harness is the baseline, and wants each harness's numbers next to it.

## The export

Each `runs.json` is an object whose `runs` list holds one entry per harness run of the batch. A run has `harness`
(the command the benchmark ran, such as `rush astra --variant base`), `case_ids`, run-level `metrics` and `score`,
and `attempts`. Each attempt has `case_id`, `attempt_no` (1, 2, 3 ... per case), `execution_status`, `verdict`
(`pass`, `fail`, or null when there is none) and its own `metrics` (`input_tokens`, `output_tokens`, `elapsed_ms`
and more).

Work from the attempts, not from the run-level `metrics` or `score`: those add up every attempt, retries included.
Compute with code, not by eye.

## The rules

- **A case's result is its last attempt.** The benchmark retries a case whose attempt broke down (a
  `worker_error`, say), so a case can have several attempts in a run. Only the attempt with the highest
  `attempt_no` counts, verdict and metrics alike; earlier attempts are ignored entirely.
- **Scored and unscored.** A case is scored when its last attempt's verdict is `pass` or `fail`. A case whose last
  attempt has no verdict is unscored: it counts toward Unscored and nowhere else, not as a failure and not in any
  mean.
- **Pool by harness.** A harness's cases are all of its cases in all the exports given, each run's cases counted
  separately (the same case in three trials is three cases).
- For each harness, over its scored cases:
  - **Passed**: the scored cases whose verdict is `pass`, out of the scored cases.
  - **Input** and **Output**: the mean of the last attempts' `input_tokens` and `output_tokens`, rounded to a whole
    number, a half rounding up.
  - **Time**: the mean of the last attempts' `elapsed_ms`, in seconds, rounded to 1 decimal, a half rounding up.
  - **Input vs baseline**: (this harness's mean input − the baseline's mean input) / the baseline's mean input ×
    100, from the unrounded means, rounded to 1 decimal, a half rounding away from zero; written with its sign
    (`+4.9%`, `-65.8%`), and as `0.0%` when it rounds to zero, the baseline itself included.
- A harness with no scored case has `none` for Input, Output, Time and Input vs baseline.

## Output format

Explain briefly, then end your reply with `<answer>` on a line of its own, then one line per harness that appears
in the exports, sorted by harness name (A to Z, as the text compares), then `</answer>` on a line of its own. Each
line is the harness name, a colon and a space, then
`passed <passed>/<scored>, unscored <unscored>, input <input>, output <output>, time <time> s, vs baseline <change>`:

```
<answer>
rush astra --variant base: passed 8/9, unscored 0, input 24742, output 4534, time 55.2 s, vs baseline 0.0%
rush astra --variant stop: passed 9/9, unscored 0, input 15475, output 4007, time 46.6 s, vs baseline -37.5%
</answer>
```

A harness with no scored case reads `passed 0/0, unscored <unscored>, input none, output none, time none s, vs
baseline none`.
