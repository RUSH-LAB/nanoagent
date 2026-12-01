---
name: return-how-many-coauthors
description: Counts the personal authors that PubMed lists on a paper. Use when asked how many coauthors a paper has.
---

# Return how many coauthors

## What to count
- Count the author rows for the paper that are given in the prompt.
- Count every row whose author type is "Author", including the first author.
- If a name appears more than once, count each appearance as a separate row.
- Ignore any row that is not an "Author" row.
- The count is a whole number; no rounding is needed.

## How to compute it
- Use the author rows supplied in the prompt; that is the only case data available.
- You may use a shell or Python to parse the rows and count them.
- Count exactly once, and return that number unchanged.

## File to write
- Write `coauthors.json` in your working directory directory, alongside the answer file.
- It must be a JSON object with exactly these three keys:
  - `pmid`: the paper's PMID, as a string.
  - `byline`: an array of the counted author rows, in the order they appear in the prompt. Each row is an object with exactly two keys:
    - `name`: the author's name exactly as shown.
    - `authtype`: the author type, which will be "Author".
  - `coauthor_count`: the number of counted author rows, as an integer.
- The `coauthor_count` value must equal the number returned as the answer.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "coauthor_count": <a whole number: number of personal authors PubMed lists on that paper, including the first>
}
```

Its fields:

- `coauthor_count` (whole number): Number of personal authors PubMed lists on that paper, including the first
