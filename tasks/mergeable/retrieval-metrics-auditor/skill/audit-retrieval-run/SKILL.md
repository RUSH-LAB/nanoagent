---
name: audit-retrieval-run
description: Compute a top-5 retrieval run's metrics (recall, precision, MRR, hit rate, empty rate, latency percentiles) from the eval harness's per-query output.
---

# Auditing a top-5 retrieval run

Our retrieval evals run each probe query through a retriever, keep its top 5 results, and write one record per
query: `query_id`, `retrieved` (the retrieved ids, best first, at most 5), `relevant` (the ground-truth ids, which
may be empty) and `latency_ms`. The harness writes either `results.jsonl` (one JSON object per line, the lists as
JSON arrays) or `results.csv` (the same four columns, each list as ids separated by spaces, an empty cell for an
empty list).

Compute with code, not by eye.

## The metrics

A query is **evaluated** when its relevant list is not empty. For each evaluated query, with *found* the number of
retrieved ids that are relevant:

- recall = found / the number of relevant ids;
- precision = found / 5, always 5, even when fewer than 5 ids were retrieved;
- reciprocal rank = 1 / the 1-based position of the first relevant retrieved id, or 0 when none is relevant;
- a hit when at least one retrieved id is relevant.

Then:

- **Queries**: every query in the file. **Evaluated**: the evaluated ones.
- **Recall@5**, **Precision@5** and **MRR**: the mean of recall, precision and reciprocal rank over the evaluated
  queries only. A query with nothing relevant is left out, not counted as zero.
- **Hit rate**: hits / evaluated queries.
- **Empty rate**: queries whose retrieved list is empty / all queries, evaluated or not.
- **Latency p50** and **p95**: over every query's latency, by the nearest-rank method: sort the n latencies
  ascending and take the value at 1-based position ceil(p / 100 × n). It is always one of the latencies, as written,
  never an interpolation.

## Output format

Explain briefly, then end your reply with `<answer>` on a line of its own, these nine lines in this order, and
`</answer>` on a line of its own. Rates are worked out exactly, then rounded to 4 decimals, a 5 in the fifth decimal rounding up (0.90625 is 0.9063), and written with all 4; latencies are written as
in the file:

```
<answer>
Queries: 20
Evaluated: 16
Recall@5: 0.8125
Precision@5: 0.3750
MRR: 0.9063
Hit rate: 0.9375
Empty rate: 0.0500
Latency p50 ms: 0.41
Latency p95 ms: 2.3
</answer>
```
