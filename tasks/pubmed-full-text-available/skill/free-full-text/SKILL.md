---
name: free-full-text
description: Check which papers on a reading list (PMIDs and DOIs) PubMed marks as free full text, by querying PubMed's E-utilities.
---

# Which papers have free full text in PubMed

Someone gives you a list of papers: by PubMed ID (PMID) or DOI (a DOI may be written `doi:10.1056/...` or as a `https://doi.org/...` link), or named as they remember them (a trial's name, the journal and year). Tell them which of the papers PubMed marks as free full text. A paper named from memory is the PubMed record of that original article: find it by searching PubMed, and answer for it by its PMID.

## Asking PubMed

Query PubMed's E-utilities, ESearch, at `https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi` with `db=pubmed`, `retmode=json` and the search in `term`. NCBI allows about three requests a second without an API key: pause between requests.

1. **Find each paper's record.** A PMID is its record if the search `<pmid>[uid]` finds it. A DOI's record is what the exact search `"<doi>"[doi]` finds (DOIs ignore case). A paper PubMed has no record of (no hit) is not free full text.
2. **Free full text** means PubMed's free full text filter, the `free full text[sb]` subset: search `(<pmid>[uid] OR <pmid>[uid] ...) AND free full text[sb]` and the records it returns are the free ones. Free full text is not only PubMed Central: an article the publisher offers free counts too, whether or not it is in PMC.

## The list

Answer for the list's entries in its order. An entry repeated (the same PMID again, or the same DOI again in any case) counts once, at its first place.

## Output format

Say briefly what you found, then end your reply with `<answer>` on a line of its own, then one line per entry with free full text, in the list's order: `PMID ` and the PMID (for an entry given by PMID or named from memory), or `DOI ` and the DOI as the list writes it (for example `PMID 31995857`, `DOI 10.1056/NEJMoa2001017`), then `</answer>` on a line of its own. If none has free full text, put the single line `None` between `<answer>` and `</answer>` instead.
