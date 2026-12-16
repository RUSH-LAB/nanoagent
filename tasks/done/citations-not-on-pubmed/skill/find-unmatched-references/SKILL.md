---
name: find-unmatched-references
description: Check a numbered reference list against PubMed with NCBI's E-utilities and report which references PubMed cannot match to exactly one record.
---

# References PubMed cannot match

Someone hands you a numbered reference list (Vancouver style: authors, title, journal abbreviation, year;volume(issue):pages, maybe `doi:...`) and wants to know which entries PubMed cannot match to a single record. Ask PubMed itself, through NCBI's E-utilities at `https://eutils.ncbi.nlm.nih.gov/entrez/eutils/`. Without an API key NCBI allows 3 requests a second, so leave about half a second between requests and retry after a short wait if you are refused.

## One lookup per reference

- **A reference that gives a DOI is looked up by its DOI and nothing else**: ESearch on PubMed for the quoted DOI, `esearch.fcgi?db=pubmed&retmode=json&term="<doi>"[doi]`. The count decides: 1 is a match, 0 is no match, more than 1 is ambiguous. If the DOI finds nothing, the reference is unmatched, even if its journal, year and pages would match a record: the DOI is what links it.
- **A reference without a DOI** is looked up with the citation matcher, `ecitmatch.cgi?db=pubmed&retmode=xml&bdata=<journal>|<year>|<volume>|<first page>|<first author's surname>|<key>|`, using the journal as the list writes it, the year, the volume, the first page and the first author's surname. A PMID back is a match; `NOT_FOUND` (or an invalid journal) is no match; `AMBIGUOUS` is ambiguous.

A reference is **unmatched** when its lookup found no record or more than one.

## The same reference twice

Merged lists repeat references. Two entries are the same reference when both are looked up by DOI and the DOIs are equal ignoring case, or both by citation and their journal, year, volume, first page and first author are equal ignoring case and extra spaces. Report an unmatched reference once, under the number where it first appears.

## Output format

Say briefly what each unmatched reference is and why, then end the reply with the answer between `<answer>` and `</answer>`, each on a line of its own, holding one line: `Unresolved:` and the numbers of the unmatched references in list order, separated by `, `, or `none`.

```
<answer>
Unresolved: 3, 8
</answer>
```
