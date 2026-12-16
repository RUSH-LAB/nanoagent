---
name: count-paper-authors
description: Count the authors PubMed lists on a paper, from its PMID, DOI or citation, by reading the paper's byline in NCBI's ESummary.
---

# Counting a paper's authors on PubMed

"How many authors" means how many personal authors PubMed's own record lists, not what the journal's page or a citation says.

## Getting the byline

- If you have a DOI or a citation rather than a PMID, find the PMID with ESearch: `https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&term=<query>&retmode=json`. For a DOI the query is `<doi>[doi]`; for a citation, combine what you know with field tags such as `[1au]` (first author), `[au]`, `[ti]` (title words), `[ta]` (journal) and `[dp]` (year), joined by `AND`. Make sure the search returns exactly the paper meant, not a correction or a comment on it.
- Fetch the record with ESummary: `https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&id=<pmid>&retmode=json&version=2.0`. The record's `authors` list is the byline: each row has a `name` and an `authtype`.
- NCBI allows about three requests a second without an API key; space your requests out and retry after a pause if you get HTTP 429.

## Counting

- Count every row whose `authtype` is `Author`, including the first author.
- A `CollectiveName` row (a consortium, collaborative group or trial group) is not a person: leave it out.
- Count each row: if the same name appears twice, it counts twice.

## Output format

Explain briefly, then end the reply with the answer between `<answer>` and `</answer>`, each on a line of its own:

```
<answer>
Authors: 12
</answer>
```
