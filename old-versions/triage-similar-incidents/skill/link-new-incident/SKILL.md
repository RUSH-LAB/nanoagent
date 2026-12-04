---
name: link-new-incident
description: Matches a new incident to the past incident most similar to it and reports how that past incident was resolved. Use it when asked to link an incident to its historical near-duplicate.
---

# Link new incident

## Goal

Find the one past incident that is the closest near-duplicate of a new incident, based only on the incident text, and report how that past incident was fixed.

## Given data

- You are given a set of past incidents and one or more new incidents.
- Each incident has an identifier, a service, a text description (its summary), and a resolution text for past incidents. New incidents do not have a resolution yet.
- Use only the incident text when choosing the match. Ignore the service, the identifier, and the resolution text for matching.

## Matching rule

- Compute the exact Jaccard similarity between the new incident’s text and every past incident’s text.
- Pick the past incident with the highest similarity.
- If there is a tie for highest similarity, any one of the tied past incidents is acceptable.

## Computing Jaccard similarity

- Lowercase the text.
- Split it into words, where a word is a consecutive run of lowercase letters and digits. Ignore punctuation and all other characters.
- Build word 3-gram shingles: each shingle is three consecutive words joined by a single space.
- If a text has only one or two words, use all of its words joined by a single space as its only shingle.
- For two texts, the similarity is:

  size of the intersection of their shingle sets divided by the size of their union.

- Round the final similarity to 4 decimal places for the answer, but use the exact unrounded value to decide which past incident is the best match.

## Reporting

- Use the past incidents file that is supplied with the case.
- Report the new incident’s identifier, the matched past incident’s identifier, the rounded similarity, and exactly how the matched past incident was resolved, copied unchanged from its record.

## Tools

The incident records are in files in your working directory. Use a shell or Python to compute the similarities exactly.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "incidents_file": "<the past incidents generated for the seed and count, incidents/incidents-<seed>-<count>.jsonl>",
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
