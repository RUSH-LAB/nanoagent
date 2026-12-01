---
name: audit-run
description: 'Computes retrieval run metrics: recall, precision, MRR, hit rate, empty rate, and latency percentiles. Use it when given per-query retrieved and relevant lists and asked for these numbers.'
---

# Audit run

## Input Data

Each query is described with:

- Its retrieved list, in best-first order and already limited to at most 5 items.
- Its relevant list, which is the ground truth and may be empty.
- Its latency in milliseconds.

A query is **evaluated** if its relevant list is non-empty. Otherwise it is unevaluated.

## Counts

- **Queries total**: count every query.
- **Queries evaluated**: count only queries with non-empty relevant lists.

## Per-Query Measures

For each evaluated query:

- **Recall** = number of retrieved items in the first 5 that are also in the relevant list ÷ number of relevant items.
- **Precision** = number of retrieved items in the first 5 that are also in the relevant list ÷ 5. Always divide by 5, even if fewer than 5 items were retrieved.
- **Reciprocal rank** = 1 ÷ the 1-based position of the first retrieved item that is in the relevant list; if no retrieved item is relevant, reciprocal rank is 0.
- **Hit** = True if at least one retrieved item is in the relevant list; otherwise False.

For every query, including unevaluated ones:

- **Empty** = True if the retrieved list is empty; otherwise False.

## Run Metrics

- **Recall@k**: the mean of the per-query recall values over evaluated queries only. Unevaluated queries are not included as zeros.
- **Precision@k**: the mean of the per-query precision values over evaluated queries only.
- **MRR**: the mean of the per-query reciprocal rank values over evaluated queries only.
- **Hit rate**: the number of evaluated queries with hit True ÷ the number of evaluated queries.
- **Empty rate**: the number of queries with empty True ÷ the total number of queries.

## Latency Percentiles

- Collect the latencies of all queries, evaluated or not.
- Sort them in ascending order.
- For a percentile *p*, use the nearest-rank method: position = ceil(*p* / 100 × *n*), where *n* is the number of latencies, and take the value at that 1-based position.
- Compute the 50th and 95th percentiles this way.
- Copy those two latency values exactly; do not round or convert them.

## Rounding

- Round each final rate (Recall@k, Precision@k, MRR, hit rate, empty rate) to 4 decimal places.
- Do not round the latency percentiles.
- Write the run identifier together with the nine computed values to `answer.json`. Do not give the answer only as a chat message.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value.

```json
{
  "run_id": "<string>",
  "queries_total": "<a whole number, not text: how many queries the run holds>",
  "queries_evaluated": "<a whole number, not text: how many queries have at least one relevant example>",
  "recall_at_k": "<a number, not text: a mean or fraction between 0 and 1, rounded to 4 decimals>",
  "precision_at_k": "<a number, not text: a mean or fraction between 0 and 1, rounded to 4 decimals>",
  "mrr": "<a number, not text: a mean or fraction between 0 and 1, rounded to 4 decimals>",
  "hit_rate": "<a number, not text: a mean or fraction between 0 and 1, rounded to 4 decimals>",
  "empty_rate": "<a number, not text: a mean or fraction between 0 and 1, rounded to 4 decimals>",
  "latency_p50_ms": "<a number, not text: milliseconds, exactly one of the run's latency_ms values (nearest-rank percentile)>",
  "latency_p95_ms": "<a number, not text: milliseconds, exactly one of the run's latency_ms values (nearest-rank percentile)>"
}
```

Its fields:

- `run_id` (text)
- `queries_total` (whole number): How many queries the run holds
- `queries_evaluated` (whole number): How many queries have at least one relevant example
- `recall_at_k` (number): A mean or fraction between 0 and 1, rounded to 4 decimals
- `precision_at_k` (number): A mean or fraction between 0 and 1, rounded to 4 decimals
- `mrr` (number): A mean or fraction between 0 and 1, rounded to 4 decimals
- `hit_rate` (number): A mean or fraction between 0 and 1, rounded to 4 decimals
- `empty_rate` (number): A mean or fraction between 0 and 1, rounded to 4 decimals
- `latency_p50_ms` (number): Milliseconds, exactly one of the run's latency_ms values (nearest-rank percentile)
- `latency_p95_ms` (number): Milliseconds, exactly one of the run's latency_ms values (nearest-rank percentile)
