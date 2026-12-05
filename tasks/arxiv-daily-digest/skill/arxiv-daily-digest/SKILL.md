---
name: arxiv-daily-digest
description: Build the arXiv digest of a watchlist of researchers for one date, and save each paper's first-version PDF under docs/raw/.
---

# arXiv daily digest

You get a watchlist of researchers and a date, and you list the papers they posted to arXiv on that date, then save each paper's PDF. The watchlist is a CSV file, usually `watchlist.csv`, with the columns `name` (a person's name) and `areas` (one or more arXiv categories or archives, separated by spaces).

## Which papers count

A paper is in the digest when both of these hold.

1. **Its first version was submitted on the date, in UTC.** That is the date part of the paper's `<published>` timestamp. The date a paper was announced or appeared in a listing does not count, and neither does the date of a later version: a paper first submitted the day before and revised on the date is not in the digest. A paper first submitted on the date is in the digest even when arXiv announced it days or weeks later, which can give it an id of a later month.
2. **One of its authors matches a watchlisted person, and its primary category is in that same person's areas.**

**Names.** Compare an author's name, exactly as its record lists it, with the person's name from the watchlist, after normalizing both: remove accents (é becomes e, ö becomes o), lowercase, delete every character that is not a letter from a to z, a digit or a space (so hyphens, periods and apostrophes vanish: `Jun-Yan` becomes `junyan`, `D.` becomes `d`), and split into words. The first word is the given name, the last word the family name, and any words between them are the middle names. The author matches the person when all of these hold:

- the family names are the same word;
- the given names are the same word, so an author listed with only an initial for the given name (`J. Smith`) never matches;
- the author has no middle names, or the first letters of the author's middle names are exactly, in order, the first letters of the person's middle names. A person with no middle names therefore matches only authors with no middle names.

**Areas.** Each area is a category (`cs.CL`, `astro-ph.GA`) or an archive (`cs`, `astro-ph`, `physics`). A paper's primary category (its `<arxiv:primary_category>`) is in a person's areas when it equals one of them, or when its archive, the part before the first dot, equals one of them. Only the primary category counts; the categories a paper is cross-listed in do not.

A paper that matches several watchlisted people is listed once.

## The records

Work from the arXiv records saved in the workspace, usually `arxiv_records.xml`, and do not query the arXiv API. The file is an Atom feed of the arXiv API's own entries: for every family name on the watchlist, each paper whose author list contains that word (the API's `au:` search), first submitted from the day before the date to the day after, or last updated on the date. So it also holds papers of other days, revisions, and authors who only share a word with a watchlisted name: apply the rules above to each entry. Each entry gives the paper's `<id>` (its abstract link, ending in its latest version, such as `v2`), `<published>` (when version 1 was submitted, in UTC), `<updated>` (when its latest version was submitted), `<title>`, every `<author><name>`, its `<arxiv:primary_category>` and every `<category>`. It holds no abstracts: write each summary from the title or from the PDF.

`arxiv.org` is the only internet host you can reach: for the abstract pages and the PDFs below.

## Each paper as it was posted

The digest reports each paper as it was posted on the date, that is its version 1, and the records describe the latest version, in the API's own form. So decide which papers count from the records, then take each counted paper's title and authors from its version 1 abstract page, `https://arxiv.org/abs/<id>v1`: the title is the text after `Title:` in the page's heading, and the authors are the names listed after `Authors:`, in order, each written as the page writes it (decode HTML entities such as `&#39;`). Do this for every paper in the digest, including those with only one version: a page can write a name differently from the records (initials run together, for instance). Everything below that says title or authors means these.

## The answer

Above the answer, write the digest for a reader: for each paper its title, authors, a two-line summary in your own words and its link, `https://arxiv.org/abs/<id>`. That part is free text and is not checked.

End your reply with `<answer>` on a line of its own, then one line per paper in ascending order of arXiv id, then `</answer>` on a line of its own. Each line is

`<id> | <title> | <authors>`

- `<id>` is the arXiv id without its version, such as `2501.01234`.
- `<title>` is the title exactly as the version 1 page gives it, with every run of whitespace (line breaks included) replaced by a single space and nothing else changed: keep its case, punctuation and any LaTeX as they are.
- `<authors>` is every author in the version 1 page's order, each name exactly as that page gives it, separated by `; `.

When no paper counts, the only line between the tags is `No new papers`.

## The saved PDFs

For each paper in the digest, create the folder `docs/raw/<first author>-<short title>-<id>-<date>` in the workspace and save in it the PDF of the paper's first version, `https://arxiv.org/pdf/<id>v1`, as `<id>v1.pdf`.

- `<first author>` is the family name of the first author on the version 1 page: the last word of their name, normalized as in the name rule.
- `<short title>` is the first three words of the version 1 title, joined by `_` (all of its words if it has fewer than three). The words come from the title with accents removed, lowercased, and every run of characters that are not a to z or 0 to 9 replaced by a single space.
- `<id>` is the arXiv id without its version, and `<date>` the digest's date as `YYYY-MM-DD`.

For example, a paper 2501.01234 by `Zoë Ann-Marie O'Neil; Raj Patel` titled `$k$-Means, Revisited: A Survey` in the digest of 7 January 2025 goes in `docs/raw/oneil-k_means_revisited-2501.01234-2025-01-07/2501.01234v1.pdf`.

`docs/raw/` holds exactly one folder per paper in the digest and no other folder.
