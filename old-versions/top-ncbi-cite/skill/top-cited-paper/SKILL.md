---
name: top-cited-paper
description: Finds the most-cited PubMed paper in a publication-date window using iCite counts. Use it when asked which paper has the most citations for a query and window.
---

# Top cited paper

## Goal

Given a search query and an inclusive publication-date window, find the PubMed paper in that window with the highest iCite citation count. Report that paper’s PubMed ID, its citation count, and the total number of papers considered.

## Input data

The case message gives the papers inside the window, their iCite citation counts, and the total number of PubMed papers that match the query and window.

## Ranking rules

- Only papers whose publication date falls inside the inclusive window are considered.
- A paper that has no iCite score is treated as having a citation count of 0.
- The paper with the highest citation count wins.
- If two or more papers tie for the highest count, the winner is the one with the numerically smallest PubMed ID.
- The total number of papers considered is the count of all matching PubMed papers in the window, including those with a count of 0.

## Compute the answer

1. Read the papers and their citation counts from the case message.
2. Treat any missing citation count as 0.
3. Select the winning paper using the ranking rules.
4. Record:
   - the winning paper’s PubMed ID as text,
   - its citation count as a whole number,
   - the total number of papers considered as a whole number.

## Write the ranking file

Create a file named `ranking.json` in the current working directory.

It must contain exactly these keys:

- `papers`: a list of objects. Each object has:
  - `pmid`: a paper’s PubMed ID, as text.
  - `citation_count`: that paper’s iCite citation count, as a whole number.
- `pmid`: the winning paper’s PubMed ID, as text.
- `citation_count`: the winning paper’s iCite citation count, as a whole number.
- `papers_considered`: the total number of papers considered, as a whole number.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "pmid": "<pubMed ID of the paper with the most iCite citations>",
  "citation_count": <a whole number: iCite citation_count of that paper; a paper iCite omits scores 0>,
  "papers_considered": <a whole number: how many PubMed hits were ranked>
}
```

Its fields:

- `pmid` (text): PubMed ID of the paper with the most iCite citations
- `citation_count` (whole number): iCite citation_count of that paper; a paper iCite omits scores 0
- `papers_considered` (whole number): How many PubMed hits were ranked
