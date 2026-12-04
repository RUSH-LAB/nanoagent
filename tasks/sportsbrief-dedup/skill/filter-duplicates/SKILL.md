---
name: filter-duplicates
description: Find which sports reports are redundant near-copies of an earlier report, by word-shingle Jaccard similarity with the same numbers, and say which report each one copies.
---

# Filter near-duplicate reports

You get reports (an id, a published time and a text), a shingle size k and a threshold in percent.

## Steps

1. **Order.** Put the reports in publication order: by published time, then by id. "Earlier" always means earlier in this order, whatever the ids say.
2. **Words.** Lower-case each text and take its words: the runs of letters and digits (`104-97` is two words, `104` and `97`; `two-year` is `two` and `year`).
3. **Shingles.** A report's shingles are the set of runs of k consecutive words. A text of k words or fewer is one shingle (all its words).
4. **Similarity** of two reports: the number of shingles they share divided by the number of distinct shingles in either, as a percent. Report it truncated (not rounded) to 4 decimals, e.g. 2/3 is 66.6666%.
5. **Numbers.** A report's numbers are the set of its runs of digits.
6. **Near-duplicate.** A pair is a near-duplicate when its exact similarity is at least the threshold (exactly at the threshold counts) and both reports have the same set of numbers. A changed score, date or stat means the pair is not a near-duplicate.
7. **Redundant.** A report is redundant when it is the later report of at least one near-duplicate pair. It duplicates the earliest such partner, even if a later partner is more similar, and its similarity is that pair's. Every other report is kept.

Compute this with code; counting shingles by hand goes wrong.

## The reply

End the reply with one line per redundant report, in publication order, then the kept reports in publication order:

```
r05: duplicate of r02 (83.3333%)
r07: duplicate of r02 (100%)
Kept: r01, r02, r03, r04, r06
```

With no redundant report, end with just the `Kept:` line.
