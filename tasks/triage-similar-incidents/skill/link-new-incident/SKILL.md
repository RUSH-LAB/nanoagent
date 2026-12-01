---
name: link-new-incident
description: Finds the past incident most similar to a given new one by word‑triplet overlap, then reports incidents_file, new_id, match_id, and jaccard. Use it to link a new incident to its duplicate and its fix.
---

# Link new incident

## Goal
Match a new incident to its most similar past incident based on their summaries, and report the past incident's resolution.

## Input Data
You are given two collections of incident records as plain text:
- Past incidents, each with an identifier, service, summary, and a non‑empty resolution.
- New incidents, each with the same fields but an empty resolution.

You are also given the identifier of the new incident to process, plus a seed and a count. The seed and count determine the filenames for the two files you must write and tell you how many past incidents exist.

## Similarity Computation
For each incident's summary, build a set of word 3‑grams:
- Lowercase every word.
- Take each run of three consecutive words and join them with a single space.
- The set of all such runs is the 3‑gram set.

For a new incident and a past incident, compute Jaccard similarity:
- Intersection = number of 3‑grams in both sets.
- Union = number of 3‑grams in either set.
- Jaccard = intersection / union (if union is zero, Jaccard is 0).

## Match Selection
Compute the Jaccard similarity between the given new incident and every past incident. Choose a past incident with the highest similarity. If several are tied, any one is acceptable. This chosen incident is the match.

Record the match's identifier, its exact resolution string, and the Jaccard value rounded to 4 decimal places.

## Files to Write
Write two JSONL files using the seed and count.

- Past incidents file: path `incidents/incidents-<seed>-<count>.jsonl`. Each line is a JSON object with keys `id`, `service`, `summary`, `resolution`, in that order. Use the past incident records exactly as given.
- New incidents file: path `incidents/new-<seed>-<count>.jsonl`. Each line is a JSON object with the same keys and order. Use the new incident records exactly as given.

## Answer
Produce the answer containing: `incidents_file` (the past incidents file path), `new_id` (the given new incident identifier), `match_id` (the chosen past incident's identifier), `jaccard` (the rounded similarity), and `resolution` (the match's exact resolution text).

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "incidents_file": "<the path of the file you wrote besides answer.json, relative to your working directory, such as reports/x.json (never absolute)>",
  "new_id": "<one of NEW-1, NEW-2, NEW-3, NEW-4, NEW-5>",
  "match_id": "<the past incident most similar to the new one>",
  "jaccard": <a number: their exact Jaccard similarity, rounded to 4 places>,
  "resolution": "<how the matched past incident was resolved, exactly as its record says>"
}
```

Its fields:

- `incidents_file` (text): The past incidents generated for the seed and count, incidents/incidents-<seed>-<count>.jsonl
- `new_id` (one of `NEW-1`, `NEW-2`, `NEW-3`, `NEW-4`, `NEW-5`): The new incident, as given
- `match_id` (text): The past incident most similar to the new one
- `jaccard` (number): Their exact Jaccard similarity, rounded to 4 places
- `resolution` (text): How the matched past incident was resolved, exactly as its record says
