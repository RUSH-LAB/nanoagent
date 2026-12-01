---
name: pack-briefing
description: Selects the optimal subset of candidate snippets to maximize total importance under a token budget for a brief. Use when given snippet list with importance and token counts.
---

# Pack briefing

## Task

You are given a set of candidate snippets, each with an importance value (a whole number from 1 to 10) and a token count (a whole number). You must choose a subset of these snippets such that the sum of their token counts does not exceed a given budget, and the sum of their importances is as large as any subset that fits within the budget can achieve. Any subset reaching that maximum total importance is correct.

## Inputs and assumptions

- The case description provides the budget and each snippet's id, importance, and token count in plain English. Use those token counts exactly as given; never count words yourself.
- The budget is a whole number.
- A snippet whose token count exceeds the budget can never be chosen.
- If the budget is 0, choose no snippets.

## Packing rules

- The goal is to maximize total importance, not token usage. There may be multiple subsets with the same maximum importance; any of them passes.
- The most important snippet alone, or the snippet with the best importance‑per‑token, is not always part of the optimal set. Leaving out one large snippet can make room for two smaller ones with a higher combined importance.
- Always check obvious candidates (the most important, the highest importance‑per‑token) against combinations.

## Search method

Work systematically rather than by instinct:

1. List every candidate set you consider as a short line containing the ids, token sums, and importance sums.
2. Before submitting, for every snippet in your current choice, try removing it and refilling the freed tokens with other snippets not in the set. Continue until no single swap raises the total importance while staying within the budget. This is a necessary and sufficient check for optimality when the number of snippets is small (as in this task).
3. Stop only when no swap improves the result.

You may use any tools (shell, Python, etc.) to compute the optimal subset; exhaustive enumeration or dynamic programming both work for lists of the size you will see.

## Workspace files

Beside the answer file, write a JSON file at `budget/<briefing>.json`, where `<briefing>` is the briefing's name as the message gives it.

That file must be one JSON object with exactly these keys:

- `briefing` (text): the briefing's name, as given
- `briefing_sha256` (text): the briefing's hash, exactly as the message gives it
- `snippets` (list): every candidate snippet, in the order the message lists them, each an object with exactly:
  - `id` (text): the snippet's id
  - `importance` (whole number): its importance
  - `tokens` (whole number): its token count, as given
  - `text` (text): its text, character for character as given
- `written_at` (text): the UTC timestamp the message asks for, in the form `YYYY-MM-DDTHH:MM:SSZ`

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "briefing": "<the briefing's name, as given>",
  "budget_tokens": <a whole number: the task's budget, as given>,
  "selected": [
    "<string>"
  ],
  "total_tokens": <a whole number: the chosen snippets' tokens added up, at most the budget>,
  "total_importance": <a whole number: the chosen snippets' importance added up>
}
```

Its fields:

- `briefing` (text): The briefing's name, as given
- `budget_tokens` (whole number): The task's budget, as given
- `selected` (list): The ids of the chosen snippets, each once, in id order; [] for none
- `total_tokens` (whole number): The chosen snippets' tokens added up, at most the budget
- `total_importance` (whole number): The chosen snippets' importance added up
