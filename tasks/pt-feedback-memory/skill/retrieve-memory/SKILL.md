---
name: retrieve-memory
description: Retrieves resolved, non-expired feedback memories by explicit context score with stable tie-breaks. Use when asked to select matching memories for a context.
---

# Retrieve memory

## Task
- Retrieve the resolved, non-expired feedback memories from the input's list of memories that match the requested context.
- Use only the data supplied in the input; do not use any external data source.
- You may use a shell or Python to help compare and sort.

## Candidate selection
- A memory is a candidate only if it has a non-empty resolution timestamp.
- Treat every timestamp as a UTC instant and compare it as UTC.
- Include a candidate when its resolution timestamp is:
  - on or before the cutoff timestamp, and
  - on or after the cutoff timestamp minus the time-to-live in days times 86,400 seconds.
- Both bounds are inclusive.
- If a memory has no resolution timestamp, or its resolution timestamp is outside that window, it is not returned.
- The observation timestamp, if any, is validated but plays no role in selection or ranking.

## Scoring
- Score each candidate as follows:
  - 4 if the memory's profile equals the requested profile.
  - 2 if the memory's symbol equals the requested symbol.
  - 1 if the memory's regime equals the requested regime.
- Use exact string comparisons for these checks.
- Add the matching values; the score is a whole number.
- No rounding is needed; the score is the exact sum of the matching values.
- If the score is 0, do not return the memory.

## Ordering and limit
- Sort all candidates with score greater than 0 by:
  1. score, descending;
  2. utility value, descending;
  3. resolution timestamp, descending (more recent first);
  4. identifier, ascending (lexicographically).
- After sorting, take only the first N hits, where N is the requested maximum number of hits.
- If fewer candidates remain than N, return all of them.
- If N is zero, return no hits.
- For each returned memory, include every requested output field.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "hits": [
    {
      "id": "<retrieved memory ID>",
      "score": <a whole number: 4 profile match + 2 symbol match + 1 regime match>
    }
  ]
}
```

Its fields:

- `hits` (list): Rank score descending, utility descending, resolution descending, id ascending
  - `id` (text): Retrieved memory ID
  - `score` (whole number): 4 profile match + 2 symbol match + 1 regime match
