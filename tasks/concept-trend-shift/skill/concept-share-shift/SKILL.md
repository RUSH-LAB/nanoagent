---
name: concept-share-shift
description: Find which research concepts grew or shrank most at a venue between two periods, as a share of all its papers, from the Anthology BibTeX and the concept tagger's output.
---

# Concepts that grew or shrank at a venue

People ask which topics took off, or faded, at a venue: compare the share of the venue's papers that mention each
concept in an earlier period and in a later one.

## The input

- The venue's BibTeX files as the ACL Anthology serves them, one `.bib` file per proceedings volume. Each entry's
  `year` field gives its year, and its `url` field ends with the entry's Anthology ID
  (`url = "https://aclanthology.org/2023.bea-1.12/"` is `2023.bea-1.12`, `https://aclanthology.org/W17-5004/` is
  `W17-5004`).
- `concepts.jsonl`, the concept tagger's output over those volumes: one JSON object per line with `concept` (its
  name) and `papers` (the Anthology IDs of the entries it tagged with that concept).

The person names the two periods (each a year or a range of years, both ends included), whether they want the
concepts that grew or the ones that shrank, and how many they want (k). They may also give the fewest papers a
concept needs; if they don't, it is 10.

## Which entries are papers

Every `@inproceedings` or `@article` entry is a paper. The `@proceedings` entry at the top of a volume is its front
matter (the volume's title page and table of contents), not a paper: it never counts toward any total, even when
the tagger tagged it, which it does when a volume's title names a concept.

## Shares

For each period, its total is the number of papers whose year is in it, **all** of them, including papers the
tagger gave no concept. A concept's count in a period is the number of those papers tagged with it, and its share is
that count divided by the period's total. Pool the period's years: do not average yearly shares.

The change of a concept is its later share minus its earlier share, in percentage points (100 times the
difference of the two shares).

## Which concepts are listed

1. A concept is considered only if it tags at least the fewest-papers number of papers over the two periods
   together (front matter never counts).
2. For concepts that **grew**, list those with a change above 0, largest change first. For concepts that **shrank**,
   list those with a change below 0, most negative first. A concept whose change is exactly 0 is in neither list.
3. Rank on the exact changes, not on rounded ones. Equal changes go in alphabetical order of the concept name, as
   Python sorts strings.
4. Give the first k, or all of them if fewer qualify.

## Output format

End your reply with `<answer>` on a line of its own, then `Papers: ` with the earlier period's total and the later
period's total separated by `, `, then one line per listed concept in ranking order, then `</answer>` on a line of
its own. A concept line is the name exactly as `concepts.jsonl` writes it, `: `, and its change in percentage
points with its sign (`+` or `-`) and exactly 2 decimals, rounded half away from zero. For example:

```
<answer>
Papers: 214, 365
grammatical error correction: +7.31
language model: +4.95
</answer>
```

When no concept qualifies, the line after `Papers:` is `none`.
