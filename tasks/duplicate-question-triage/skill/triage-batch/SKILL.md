---
name: triage-batch
description: Identifies duplicate forum posts among candidate existing posts for batches of six. Use when asked which earlier post a new post repeats.
---

# Triage batch

## Overview

You are given six new questions. Each has five candidate existing questions, labelled c1 to c5. For each new question, choose the one candidate it duplicates, or none if no candidate does.

A candidate is a duplicate when its answers would answer the new question: the same question in different words, with different data or notation, or a more general question that covers the new one. A candidate that only shares the topic, asks something else about it, or is a follow-up is not a duplicate. At most one candidate is correct for each new question.

## Rules

- Base your decision on what each question actually asks, not on wording.
- The shared-word similarity score is only a hint. Duplicates may share few words; non-duplicates may share many.
- Compare each new question against all five candidates before deciding.
- In every batch, exactly four of the six new questions have their duplicate among the candidates, and exactly two have none.
- No candidate slot is the correct answer more than twice in the batch.

## How to decide

Read the new question’s title and excerpt. Then read each candidate’s title and excerpt. Ask: “Would this candidate’s existing answers fully answer the new question?” If yes, choose that candidate. If not, reject it. If no candidate fits, choose none.

When uncertain, use the batch constraints: four duplicates total, two none, and each candidate slot at most twice, to pick the most plausible choice.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "batch": <a whole number: the batch number, as given>,
  "q1_q2": {
    "q1": "<one of c1, c2, c3, c4, c5, none>",
    "q2": "<one of c1, c2, c3, c4, c5, none>"
  },
  "q3_q4": {
    "q3": "<one of c1, c2, c3, c4, c5, none>",
    "q4": "<one of c1, c2, c3, c4, c5, none>"
  },
  "q5_q6": {
    "q5": "<one of c1, c2, c3, c4, c5, none>",
    "q6": "<one of c1, c2, c3, c4, c5, none>"
  }
}
```

Its fields:

- `batch` (whole number): The batch number, as given
- `q1_q2` (object): The choices for q1 and q2
  - `q1` (one of `c1`, `c2`, `c3`, `c4`, `c5`, `none`): The candidate (c1 to c5) that this new question duplicates, or none when no candidate does
  - `q2` (one of `c1`, `c2`, `c3`, `c4`, `c5`, `none`): The candidate (c1 to c5) that this new question duplicates, or none when no candidate does
- `q3_q4` (object): The choices for q3 and q4
  - `q3` (one of `c1`, `c2`, `c3`, `c4`, `c5`, `none`): The candidate (c1 to c5) that this new question duplicates, or none when no candidate does
  - `q4` (one of `c1`, `c2`, `c3`, `c4`, `c5`, `none`): The candidate (c1 to c5) that this new question duplicates, or none when no candidate does
- `q5_q6` (object): The choices for q5 and q6
  - `q5` (one of `c1`, `c2`, `c3`, `c4`, `c5`, `none`): The candidate (c1 to c5) that this new question duplicates, or none when no candidate does
  - `q6` (one of `c1`, `c2`, `c3`, `c4`, `c5`, `none`): The candidate (c1 to c5) that this new question duplicates, or none when no candidate does
