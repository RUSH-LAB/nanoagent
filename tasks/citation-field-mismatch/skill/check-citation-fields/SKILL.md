---
name: check-citation-fields
description: Check a numbered Vancouver reference list against PubMed and flag each entry whose title, year, author list, or journal does not match the record.
---

# Check a reference list against PubMed

Someone hands you a numbered reference list, Vancouver style, and wants to know which entries disagree with PubMed. Compare four things only: the title, the year, the author list, and the journal. Ask PubMed itself, through NCBI's E-utilities at `https://eutils.ncbi.nlm.nih.gov/entrez/eutils/`. Without an API key NCBI allows 3 requests a second, so leave about half a second between requests and retry after a short wait if you are refused.

## Finding the record

Each reference is one line. It starts with its number, a period and a space. A blank line is not a reference.

- **A reference that gives a DOI is looked up by its DOI and nothing else.** ESearch on PubMed for the quoted DOI, `esearch.fcgi?db=pubmed&retmode=json&term="<doi>"[doi]`. One hit is the record. None, or more than one, and the reference is unresolved: do not fall back to the title or the citation, and do not guess which fields are wrong.
- **A reference without a DOI** is looked up with the citation matcher, `ecitmatch.cgi?db=pubmed&retmode=xml&bdata=<journal>|<year>|<volume>|<first page>|<first author's surname>|<key>|`. Use the journal as the line writes it, the year, the volume, the first page and the first author's surname. The year is the four digits immediately before the semicolon. The volume is the digits after that semicolon, up to a parenthesis or a colon. The first page is the digits at the start of the page range. The surname is the first author's surname, without initials. A PMID back is the record. `NOT_FOUND`, an invalid journal, or `AMBIGUOUS` is unresolved.

Fetch that one record with EFetch, `efetch.fcgi?db=pubmed&retmode=xml&id=<pmid>`.

## Reading the reference

Ignore a trailing `doi:`. The year is the four digits immediately before `;`. The journal is the text with no period in it between the period that precedes it and the period before the year, as in `vaccine. N Engl J Med. 2020;`. The authors are everything before the first `. `, and the title is what sits between that and the journal.

Authors are separated by commas. A final `et al` is not an author. It means the list goes on. A trailing `Jr`, `Sr`, `II`, `III` or `IV` is a suffix, not initials. Initials are the last word when it is one to three capital letters, periods allowed, as in `JA` or `J.A.`. The surname is the words in front of the initials, so `van der Berg JA` has surname `van der Berg`. A name with no initials is a group name.

## What counts as a mismatch

Compare the reference to the fetched record.

The title mismatches unless the two are the same with case ignored, runs of spaces collapsed, and one trailing period removed. Any other punctuation stays, so a changed word is a mismatch.

The year is the journal issue's publication year, the `PubDate` year under `JournalIssue`, not an electronic publication date. It mismatches when the four digits differ.

The journal mismatches unless, with periods removed and spaces collapsed, it equals either the record's ISO abbreviation or its full journal title. `The New England Journal of Medicine` matches the full title of the New England Journal of Medicine. `N Engl J Med` matches the abbreviation. A name that is neither, such as `NEJM`, or `Nature Genetics` for a Nature paper, mismatches.

Authors are compared in the record's order. A person matches when the surname matches and the initials match, ignoring periods and case. A group name matches a collective author, with spaces collapsed. A collective author counts in the position PubMed lists it. `et al` is correct only when the named authors are exactly the start of that list, in order, and the record has at least one further author. Naming every author and then adding `et al` is still an author mismatch. Without `et al`, the lists must be the same length and the same names in the same order. One wrong initial is a mismatch.

## Output format

Explain briefly, then end the reply with `<answer>` on a line of its own, then one line per reference that is unresolved or has a mismatch, in list order, then `</answer>` on a line of its own. A mismatch line is the reference's number, a space, and the mismatched fields in this order, separated by a comma and a space: `title`, `year`, `authors`, `journal`. An unresolved reference is its number, a space, and `unresolved`, with no field names. When every reference matches, the only line is `none`.

```
<answer>
2 authors
5 title, year
</answer>
```
