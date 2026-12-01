---
name: audit-calls
description: Audits an API call log for model swaps by comparing outputs to known models' reference outputs. Use it when asked whether each call truly came from the model it claims.
---

# Audit calls

## Job

Audit every call in the API call log supplied in the case. You are given the known models, the probe prompts, each known model's reference output for each probe prompt, and the ordered list of API calls. For each call, decide whether its output matches one or more known model reference outputs and whether the model named by the call is one of those matches. Work from the data in the message; use a shell, Python, or other tools as you like.

## Only verifiable calls can be compared

A call is `unverifiable` if:

- its temperature is not exactly 0, or
- its prompt identifier is not one of the probe prompts.

Do not compare an unverifiable call's output to any reference output, even if it appears identical.

## Matching

For each verifiable call, compare its output with every known model's reference output for the same prompt. Equality is exact, character for character. One different word, one punctuation mark, or one trailing space means no match.

The matching models are all known models whose reference output for that prompt equals the call's output exactly. If two known models share the same reference and it matches, both match. Write the matching model names sorted by model name, A to Z.

## Verdicts

- `genuine`: the model the call claims is in the matching models.
- `swapped`: the matching models are not empty, but the model the call claims is not among them. This includes a call claiming a model that is not one of the known models.
- `unknown`: the matching models are empty. Do not name a model for an unknown call even if the output is close to a reference.
- `unverifiable`: temperature not exactly 0, or prompt identifier not one of the probes; matching models are empty.

Submit one audit for each call, in the log's order, with the call's identifier, verdict, and matching models. For `unknown` and `unverifiable`, matching models are empty.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "audits": [
    {
      "call_id": "<the call's id in the log>",
      "verdict": "<one of genuine, swapped, unknown, unverifiable>",
      "matched_models": [
        "<string>"
      ]
    }
  ]
}
```

Its fields:

- `audits` (list): One audit per call, in the log's order
  - `call_id` (text): The call's id in the log
  - `verdict` (one of `genuine`, `swapped`, `unknown`, `unverifiable`): The call's verdict
  - `matched_models` (list): The known models whose reference output for the call's prompt equals its output exactly, sorted by name; empty for an unverifiable call
