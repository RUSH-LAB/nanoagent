---
name: audit-trace
description: Audits a LangChain trace's latency, LLM calls, failures, tokens, cost, and critical path. Use it when asked to audit a run trace.
---

# Audit trace

## Task

You are given a LangChain run trace and its price table. The runs are connected by parent links; all needed data is in the message. Compute the audit values yourself, using a shell or Python if you like.

## Structure

- Each run has an id and one parent link, except the root, which has no parent.
- Runs are listed by id, not in tree order. Use the parent links to reconstruct the tree.
- The root is depth 0; each child is one depth level deeper than its parent.

## Calculations

- Root: the run with no parent.
- Run count: the total number of runs in the trace.
- Total latency: the root's finish time minus its start time, in milliseconds.
- LLM calls: the number of runs whose kind is LLM, including failed ones.
- Failed runs: the ids of all runs, of any kind, whose outcome is error, sorted ascending.
- Token totals: separately sum the input token counts and the output token counts over all LLM runs, failed ones included.
- Cost: for every LLM run, compute input tokens times the model's price per million input tokens, plus output tokens times the model's price per million output tokens, divided by one million; sum these amounts across all LLM runs and round to six decimal places. Use the model associated with the run and the prices in the trace's price table.
- Slowest LLM run: the LLM run with the largest duration (finish time minus start time). On a tie, choose the smallest id.
- Critical path: begin at the root and repeatedly move to the child with the largest finish time; on a tie, choose the smallest id. Stop when the current run has no children. List the ids from the root through that final run.
- Maximum depth: the largest depth of any run, with the root at depth 0.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value.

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
