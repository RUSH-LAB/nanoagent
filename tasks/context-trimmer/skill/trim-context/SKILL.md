---
name: trim-context
description: Applies a fixed eviction policy per conversation, reporting kept ids, evicted ids, final token total, and status. Use it when asked to trim histories to fit limits.
---

# Trim context

## Job
You are given a file containing one or more conversations. Each conversation has messages with ids, roles, token counts, and optional tool-call/tool-result pairings, plus a token limit. Apply the eviction policy to every conversation and report the kept ids, evicted ids, final token total, and status.

## Counting
- Every token count is a whole number given in the input.
- A conversation's total is the sum of its messages' token counts.
- Never estimate, round, or alter any token count.
- The reported total is that whole-number sum; when a case produces one of the totals 83, 85, or 95, report that exact number.

## Protected Messages
- Never evict a message whose role is `system`.
- Never evict the last message whose role is `user` in the conversation.
- All other messages may be evicted if needed.

## Nothing to Do
- If a conversation's total is already at most its limit, keep every message id in the conversation's original order, evict nothing, leave the total unchanged, and mark the status `unchanged`.
- At exactly the limit, the same rule applies.

## Evicting
- Otherwise evict one item at a time, checking the total after each eviction, and stop as soon as the total is at most the limit.
- First pass: evict tool-result messages, oldest first; their corresponding tool-call messages stay.
- Second pass, only if still over: evict the remaining unprotected messages, oldest first. If a tool-call message is evicted, take its still-present tool-result message with it as one step.

## Status and Labels
- If everything unprotected has been evicted and the total is still over the limit, only protected messages remain and the status is `overflow`.
- If anything was evicted and the total fits, the status is `trimmed`.
- The result objects may be keyed by conversation names. In the supplied shape those keys can be `steady`, `one_over`, `two_phase`, and `overflow`. The `steady` key applies when nothing was evicted and the status is `unchanged`; `one_over` and `two_phase` apply when evictions were needed and the status is `trimmed`; `overflow` applies when the overflow status is reached.

## Reporting Order
- The kept list is in the conversation's own order, oldest first.
- The evicted list is in the order the items were evicted, which may differ from the original message order.

## Plan
Perform exactly three steps, nothing else:
1. Read the input file exactly as given in the task.
2. Compute the trim for every conversation and produce the report once.
3. Submit that report.

Provide a brief reasoning note: one line per conversation, no prose.

## Other Tools
You may use your own tools, such as a shell or Python, to read and process the file. Do not use any alternative method that removes the oldest messages regardless of protection; that is not this policy and its result is not the answer.

## Files to Write
Write three files under a `reports` directory, in a subdirectory whose name is the run id.

- **`run.json`** is a JSON object with exactly one key: `run`.
- **`conversations.json`** is a JSON object with exactly three keys: `run`, `conversations`, and `sha256`.
- **`trims.json`** is a JSON object with exactly two keys: `task` and `trims`. The `trims` object contains one entry per conversation, keyed by the conversation's name exactly as written in the input; in the supplied shape those keys can be `steady`, `one_over`, `two_phase`, and `overflow`. Each entry is an object with exactly four keys: `kept`, `evicted`, `total`, and `status`.

## Submit
Submit exactly the computed report, changing nothing. Do not replace it with a summary.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "task": {
    "conversations": "<the conversations file, relative to your working directory, e.g. conversations.json>"
  },
  "run": "<string>",
  "trims": [
    {
      "conversation": "<the conversation's name, exactly as the file writes it>",
      "kept": [
        "<string>"
      ],
      "evicted": [
        "<string>"
      ],
      "total": <a whole number: the tokens the kept messages add up to>,
      "status": "<one of unchanged, trimmed, overflow>"
    }
  ]
}
```

Its fields:

- `task` (object): The task input, exactly as given
  - `conversations` (text): The conversations file, relative to your working directory, e.g. conversations.json
- `run` (text)
- `trims` (list): One entry per conversation, in the file's order
  - `conversation` (text): The conversation's name, exactly as the file writes it
  - `kept` (list): The ids still in the context, in the conversation's own order
  - `evicted` (list): The ids evicted, in the order they were evicted; [] when none was
  - `total` (whole number): The tokens the kept messages add up to
  - `status` (one of `unchanged`, `trimmed`, `overflow`): unchanged
