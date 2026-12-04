---
name: canonicalize-concepts
description: Normalizes raw paper keywords into sorted, deduplicated canonical concepts using fixed rules and an alias table. Use when asked to clean keyword lists per paper.
---

# Canonicalize concepts

## Task

You are given papers, each with a list of raw keywords, plus an alias table. For every paper, turn each raw keyword into one canonical concept by applying the rules below, then produce one deduplicated sorted list for that paper. You may use your own shell or Python tools to compute the result; no supplied tool does this normalization for you.

## Normalization

For each raw keyword, apply in order:

1. Lowercase it.
2. Replace every `-`, `_`, and `/` with a space.
3. Remove every character that is not a lowercase letter, digit, or space.
4. Collapse consecutive spaces into one space and strip leading and trailing spaces.
5. If the result is empty, drop that keyword; it contributes nothing.

## Alias resolution

After normalization, check the alias table.

- If the normalized keyword is a key, replace it with its value.
- Keep replacing while the new value is also a key that maps to something different.
- A key that maps to itself stops the chain; the current value is final.

If alias resolution changed the keyword, or the keyword is a self-mapped key, the result is final and plural stripping is skipped. A protected word is a key that maps to itself; protection applies only when the whole normalized keyword is that key, not when the same word appears inside a longer keyword. An alias result is final even if it ends in `s`.

## Plural stripping

Apply only when the task's plural-stripping flag is true and alias resolution did not apply. It applies to the last word of the keyword only: the text after the last space, or the whole keyword if there is no space. Leave every other word unchanged.

For that last word:

- If it ends in `ies`: replace `ies` with `y` only when the word is longer than 4 letters; otherwise leave it unchanged (`ties` stays `ties`).
- Else if it ends in `ss`, `us`, or `is`, leave it unchanged.
- Else if it ends in `s` and is longer than 3 letters, remove the final `s`.

Then look the whole singularized keyword up in the alias table and resolve it as in Alias resolution. If it is not an alias key, the singularized form is final.

## Per-paper rules

Collect all final forms for the paper, remove duplicates, and sort them ascending using Python's default string order. A paper with no keywords, or with none surviving normalization, still appears with an empty concept list.

Sort the papers by paper id ascending using Python's default string order, so `E10` comes before `E2`. Preserve the task's dataset identifier and plural-stripping flag exactly as given.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "dataset": "<one of small, standard, edge-cases>",
  "strip_plurals": <true or false: the task's strip_plurals, copied unchanged>,
  "papers": [
    {
      "paper_id": "<the paper's id, unique within the dataset>",
      "concepts": [
        "<a final form>"
      ]
    }
  ]
}
```

Its fields:

- `dataset` (one of `small`, `standard`, `edge-cases`): The task's dataset, copied unchanged
- `strip_plurals` (true or false): The task's strip_plurals, copied unchanged
- `papers` (list)
  - `paper_id` (text): The paper's id, unique within the dataset
  - `concepts` (list): The paper's final forms, unique and sorted ascending; [] when none survive
