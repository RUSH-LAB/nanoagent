---
name: return-the-pubmed-article
description: Finds the most related PubMed article to a given PMID using neighbor scores, with tie-breaking by smaller PMID. Use it to return the top related PMID and its score.
---

# Return the pubmed article

## Goal
Given a query PMID and a list of candidate articles with similarity scores, determine which candidate is most related to the query.

## Input Data
The message provides:
- The query PMID (the article for which we need the most related other article).
- A list of candidate articles, each with:
  - An identifier (PMID)
  - An integer similarity score

Work from this list; do not query PubMed again.

## Steps
1. Extract the query PMID.
2. Extract the list of candidates, each with its PMID and score.
3. Ignore the query PMID itself if it appears in the list (it should not be considered a candidate).
4. Find the candidate with the highest score.
5. If two or more candidates have the same highest score, choose the one with the numerically smallest PMID (compare PMIDs as integers, not as strings).
6. The selected candidate’s PMID and its score are the result.

## Writing the Neighbors File
- The agent must write a file named `neighbors.json` in the current working directory.
- This file must contain the exact data as received, every neighbor in the order the message lists them, formatted as a JSON object with this structure:
  - A key `pmid` whose value is the query PMID (as a string).
  - A key `neighbors` whose value is an array of objects, each object having:
    - `pmid`: the candidate’s PMID (string)
    - `neighbor_score`: the candidate’s integer score

## Tie‑Breaking
- When scores are tied, pick the candidate with the smaller PMID numerically (e.g., 123 < 124). Do not use lexicographic order.

## Answer
- Provide the selected PMID and its score as the result. The score must be the integer value from the input, unchanged.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "related_pmid": "<pubMed ID of the other article with the highest neighbor score>",
  "neighbor_score": <a whole number: eLink score of that article; the query PMID is excluded>
}
```

Its fields:

- `related_pmid` (text): PubMed ID of the other article with the highest neighbor score
- `neighbor_score` (whole number): ELink score of that article; the query PMID is excluded
