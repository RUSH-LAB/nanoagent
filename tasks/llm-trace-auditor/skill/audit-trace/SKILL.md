---
name: audit-trace
description: Audit an LLM application's run trace (latency, LLM calls, failures, tokens, cost, slowest call, critical path and depth) from the tracer's export of its runs.
---

# Audit an LLM run trace

A trace is one request through an LLM application (a LangChain-style chain or agent), recorded as a tree of runs.
The person gives you the tracer's export, `runs.json`: a list of runs, each with `id`, `parent_id` (null for the
root), `name`, `run_type` (`chain`, `llm`, `retriever`, `tool`, `parser`, ...), `status` (`success` or `error`),
`error`, `model` (for an `llm` run), `prompt_tokens`, `completion_tokens`, and `start_time` and `end_time` as ISO
timestamps. The runs are listed by id, not in tree order. The person gives the price of each model, in dollars per
million input (prompt) and output (completion) tokens.

## What to work out

Turn every time into milliseconds; only differences between times matter.

1. **Root**: the run whose `parent_id` is null.
2. **Runs**: how many runs there are.
3. **Latency**: the root's end time minus its start time, in milliseconds.
4. **LLM calls**: the number of `llm` runs, failed ones included.
5. **Failed**: the ids of every run of any type whose status is `error`, sorted. A chain that ends in error counts
   too, not only the LLM calls.
6. **Tokens**: prompt and completion tokens, each summed over every `llm` run (failed ones included).
7. **Cost**: the sum over `llm` runs of prompt tokens × that model's input price / 1,000,000 plus completion tokens
   × its output price / 1,000,000, each run at its own model's price, rounded to 6 decimals, a half rounding up (0.0007185 is 0.000719).
8. **Slowest LLM call**: the `llm` run with the largest end time minus start time; on a tie, the smallest id.
9. **Critical path**: start at the root and repeatedly step to the child that ends last (the largest end time, not
   the longest duration; on a tie, the smallest id) until a run with no children. List every id on the way, root
   first.
10. **Max depth**: the largest depth of any run, the root being depth 0 and a child one deeper than its parent.

Ids compare as text.

## Output format

Explain briefly what you found, then end your reply with `<answer>` on a line of its own, then these eleven lines in
this order, then `</answer>` on a line of its own:

```
<answer>
Root: run-07
Runs: 9
Latency ms: 4210
LLM calls: 2
Failed: run-03, run-07
Prompt tokens: 1530
Completion tokens: 402
Cost: 0.001368
Slowest LLM call: run-05
Critical path: run-07, run-02, run-05
Max depth: 2
</answer>
```

`Failed` is `none` when no run failed, and `Slowest LLM call` is `none` when there is no `llm` run. The cost is in
dollars with exactly 6 decimals and no currency sign; ids in a list are separated by a comma and a space.
