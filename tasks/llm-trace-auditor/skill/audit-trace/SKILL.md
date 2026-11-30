---
name: audit-trace
description: Audits a LangChain trace run: latency, LLM calls, failures, tokens, cost, critical path, depth. Use when given a trace to analyze.
---

# Audit trace

## Job

Audit every run in the supplied LangChain trace. You are given the runs and a price table. Compute every metric yourself and write the trace identifier together with the metrics to `answer.json`. Do not give the answer only as a chat message.

## Build the run tree

- One run has no parent; that run is the root.
- Every other run has a parent link to another run.
- Runs are described by identifier, not in tree order, so reconstruct the tree from the parent links.
- The depth of the root is 0; a run one link below its parent has depth one more.
- The largest depth of any run is the required maximum depth.

## Metrics

- **Run count**: the total number of runs described, of any kind or status.
- **Total latency**: the root run’s finish time minus its start time, in milliseconds.
- **LLM calls**: the number of runs whose kind is LLM, including failed LLM runs.
- **Failed runs**: every run, of any kind, whose status is error. List their identifiers sorted ascending.
- **Token totals**: for all LLM runs, sum the input tokens and the output tokens separately. Include failed LLM runs.
- **Cost**: for each LLM run, multiply its input tokens by that run’s model’s price per million input tokens and its output tokens by the model’s price per million output tokens, divide each by 1,000,000, and add the two amounts. Sum this over all LLM runs, then round the total to 6 decimal places.
- **Slowest LLM run**: the LLM run with the largest duration, where duration is finish time minus start time. On a tie, use the smallest identifier.

## Critical path

- Start at the root.
- At each step, look at the children of the current run and choose the child with the largest finish time.
- On a tie between children, choose the smallest identifier.
- Stop when the chosen run has no children.
- The critical path is every run identifier chosen, in order from the root through that final run.

## Ties and checks

- Apply the tie rules exactly, especially when times are equal.
- Check that exactly one root exists and that every non-root run is reachable from the root.
- Use a shell, Python, or any available tools to compute or verify the values.

## Your answer

Write `answer.json` in the current directory: one JSON object of this shape, each `<...>` replaced by its value.

```json
{
  "trace_id": "<string>",
  "root_run_id": "<the run with no parent>",
  "run_count": "<a whole number, not text: how many runs the trace holds>",
  "total_latency_ms": "<a whole number, not text: the root run's end_ms minus its start_ms>",
  "llm_calls": "<a whole number, not text: how many runs have run_type llm, failed ones included>",
  "failed_run_ids": [
    "<string>"
  ],
  "prompt_tokens": "<a whole number, not text: prompt tokens summed over every llm run>",
  "completion_tokens": "<a whole number, not text: completion tokens summed over every llm run>",
  "cost_usd": "<a number, not text: sum over llm runs of the tokens times their model's price per million, rounded to 6 decimals>",
  "slowest_llm_run_id": "<the llm run with the longest end_ms - start_ms; on a tie, the smallest id>",
  "critical_path": [
    "<string>"
  ],
  "max_depth": "<a whole number, not text: the deepest run's depth, the root being 0>"
}
```

Its fields:

- `trace_id` (text)
- `root_run_id` (text): The run with no parent
- `run_count` (whole number): How many runs the trace holds
- `total_latency_ms` (whole number): The root run's end_ms minus its start_ms
- `llm_calls` (whole number): How many runs have run_type llm, failed ones included
- `failed_run_ids` (list): The ids of every run with status error, sorted
- `prompt_tokens` (whole number): Prompt tokens summed over every llm run
- `completion_tokens` (whole number): Completion tokens summed over every llm run
- `cost_usd` (number): Sum over llm runs of the tokens times their model's price per million, rounded to 6 decimals
- `slowest_llm_run_id` (text): The llm run with the longest end_ms - start_ms; on a tie, the smallest id
- `critical_path` (list): Run ids from the root down
- `max_depth` (whole number): The deepest run's depth, the root being 0
