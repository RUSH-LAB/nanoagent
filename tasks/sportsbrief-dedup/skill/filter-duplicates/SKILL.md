---
name: filter-duplicates
description: Finds redundant reports in a corpus using word-shingle similarity and matching numbers. Use when asked which reports duplicate an earlier report.
---

# Filter duplicates

## Goal

Identify which reports are redundant copies of an earlier report. A report is redundant when it is the later member of at least one near-duplicate pair. For each redundant report, name the earliest earlier report it duplicates and the similarity percentage for that pair. All other reports are kept.

## Input

The message provides a corpus identifier, a shingle size, a similarity threshold, and a list of reports in publication order. Publication order is by published time, then by report id. Each report has an id, a published time, a source, and a text.

Use only the data in the message. You may use a shell or Python to compute the result.

## Similarity

For every pair of reports, with one earlier and one later, compute the word-shingle Jaccard similarity:

- Lower-case each text.
- Split into words: maximal runs of letters or digits.
- Form shingles: all runs of consecutive words, exactly as many as the given shingle size.
- If a text has fewer words than the shingle size, treat the whole text as one shingle.
- The similarity percentage is the size of the intersection of the two shingle sets divided by the size of their union, expressed as a percentage.
- Truncate the result to four decimal places; never round.

## Numbers

For each pair, compare the set of runs of digits in the two texts. The pair can be a near-duplicate only when these two sets are identical. If a score, date, or count changed, the sets differ and the pair is not a near-duplicate.

A later report can still be redundant through another pair with an earlier report, even if one pair fails because its numbers differ.

## Near-duplicate criterion

A pair is a near-duplicate when both conditions hold:

- The computed similarity percentage, compared exactly as a number, is at least the given threshold.
- The two texts have the same set of digit runs.

## Redundancy and duplicate assignment

A report is redundant when it is the later member of at least one near-duplicate pair.

For a redundant report, the report it duplicates is the earliest earlier report, in publication order, with which it forms a near-duplicate pair. Report the similarity percentage for that pair exactly as computed, never rounded.

Every report appears exactly once: either redundant or kept. Reports that are not redundant are kept.

## Workspace file

In addition to the main answer, write a JSON file at `dedup/<corpus>-k<shingle size>.json` (for example, corpus `week-01` with shingle size 5 goes to `dedup/week-01-k5.json`).

This file must be a JSON object with exactly these keys:

- `corpus`
- `corpus_sha256`
- `reports`
- `shingle_size`
- `written_at`

Within that object, `reports` must be an array of objects, each with exactly these keys:

- `id`
- `published`
- `source`
- `text`

The array must contain one object per report, in the same order as the reports in the message. Copy every value exactly as provided; do not recompute, reorder, or alter any of them. `corpus` and `shingle_size` are the task's corpus and shingle size (the shingle size a whole number, not text); `corpus_sha256` and `written_at` are the corpus checksum and the written timestamp that the message gives, as text.

## General rules

- Compare similarity to the threshold exactly as given: a value equal to the threshold qualifies; a value just below it does not.
- Never round similarity percentages; always truncate to four decimal places.
- Always produce an answer; there is no refusal.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "corpus": "<one of week-01, week-02, week-03>",
  "shingle_size": <a whole number: the task's shingle size, as given>,
  "min_similarity_percent": <a whole number: the task's threshold, as given>,
  "redundant": [
    {
      "report": "<the redundant report's id>",
      "duplicate_of": "<the earliest earlier report it is a near-duplicate of>",
      "similarity_percent": <a number: that pair's similarity percent, truncated to four decimals>
    }
  ],
  "kept": [
    "<string>"
  ]
}
```

Its fields:

- `corpus` (one of `week-01`, `week-02`, `week-03`): The task's corpus, as given
- `shingle_size` (whole number): The task's shingle size, as given
- `min_similarity_percent` (whole number): The task's threshold, as given
- `redundant` (list): Every redundant report, in publication order; [] for none
  - `report` (text): The redundant report's id
  - `duplicate_of` (text): The earliest earlier report it is a near-duplicate of
  - `similarity_percent` (number): That pair's similarity percent, truncated to four decimals
- `kept` (list): Every other report's id, in publication order
