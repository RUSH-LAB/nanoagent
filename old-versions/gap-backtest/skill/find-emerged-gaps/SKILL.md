---
name: find-emerged-gaps
description: Counts research gaps existing by a cutoff and finds which later co-occurred enough. Use for backtesting gap emergence.
---

# Find emerged gaps

## Job

You are given the data for one case: the corpus of papers, their publication years, the concepts with their names, embeddings, and paper mentions, and the task parameters. You must work out the answer yourself, using any tools you like.

The task has two parts:

1. Find the research gaps that existed by a cutoff year, judged only from papers published up to and including that year.
2. For each such gap, find whether it was studied together at least a given minimum number of times in the years after the cutoff.

## Key definitions

- **Corpus span**: from the first year to the last year covered by the papers in the dataset.
- **Range**: a contiguous set of years from a start year through an end year, inclusive, within the corpus span.
- **A concept's papers in a range**: the set of papers published during that range that mention the concept.
- **Frequent in a range**: a concept is frequent if at least the given minimum number of its papers fall in that range.
- **Similar**: two concepts are similar when the cosine of their embeddings is at least the given similarity threshold.
- **Nested**: one concept is nested inside another when one concept's name is contained inside the other's name.
- **Jaccard similarity**: for two concepts in a range, the size of the intersection of their paper sets divided by the size of their union.
- **Gap**: a pair of distinct concepts that are both frequent in the range, similar, not nested, and whose Jaccard similarity is at most the given maximum Jaccard value.
- **Co-occurrence count**: the number of papers in a range that mention both concepts.

## Stages

- The **before stage** runs from the corpus's first year through the cutoff year, inclusive.
- The **after stage** runs from the year after the cutoff through the corpus's last year, inclusive.
- If the cutoff is the corpus's last year, the after stage is empty, and no gap can emerge.

A gap **emerges** when it is a gap in the before stage and its co-occurrence count in the after stage is at least the given minimum growth count.

## Steps

1. Read the corpus data and the parameters from your message.
2. For each concept, collect its papers in the before stage.
3. Determine which concepts are frequent in the before stage.
4. Consider every unordered pair of distinct concepts. A pair is a **related pair** when both concepts are frequent, their embedding cosine similarity is at least the similarity threshold, and they are not nested.
5. For each related pair, compute the Jaccard similarity using the before-stage paper sets. If it is at most the maximum Jaccard value, the pair is a **gap** in the before stage.
6. Record every gap and its details.
7. For every gap, compute its co-occurrence count in the after stage. If the after stage is empty, that count is zero for every gap.
8. A gap emerges exactly when its after-stage co-occurrence count is at least the minimum growth count.

Use exact arithmetic. Do not round intermediate results. If you use floating point for cosine similarity, use enough precision and only a tolerance that compensates for numerical error, not for the comparison itself.

## Output files

Write these two JSON files in addition to `answer.json`. Create the `gaps/` and `counts/` directories if they do not exist. If your working directory already holds a file at one of these paths, it is that file, already made by these rules: read it and leave it unchanged.

### Gaps file

Path:

`gaps/{dataset}-{before_start}-{before_end}-m{min_papers}-t{similarity_threshold}-j{max_jaccard}.json`

- `{dataset}` is the dataset's name.
- `{before_start}` and `{before_end}` are the first and last years of the before stage.
- `{min_papers}` is the integer minimum number of papers for frequency.
- `{similarity_threshold}` and `{max_jaccard}` are the threshold and maximum Jaccard values formatted as decimal strings with three digits after the decimal point.
- The file name without the `.json` extension is the `gap_set_id`.

JSON shape:

```json
{
  "gap_set_id": "string",
  "dataset": "string",
  "first_year": integer,
  "last_year": integer,
  "min_papers": integer,
  "threshold": "string",
  "max_jaccard": "string",
  "corpus_first_year": integer,
  "corpus_last_year": integer,
  "related_pairs": integer,
  "gap_count": integer,
  "gaps": [
    {
      "a": "string",
      "b": "string",
      "intersection": integer,
      "union": integer,
      "together_by_year": [integer]
    }
  ]
}
```

Meanings of the keys:

- `gap_set_id`: the file name without `.json`.
- `dataset`: the dataset's name.
- `first_year`, `last_year`: the before stage's start and end years.
- `min_papers`: the minimum number of papers for frequency.
- `threshold`: the similarity threshold as a decimal string, written exactly as your message gives it (only the file name pads it to three digits after the decimal point).
- `max_jaccard`: the maximum Jaccard value as a decimal string, written exactly as your message gives it (only the file name pads it to three digits after the decimal point).
- `corpus_first_year`, `corpus_last_year`: the corpus's first and last years.
- `related_pairs`: the number of candidate pairs that were frequent, similar, and not nested, before applying the Jaccard filter.
- `gap_count`: the number of gaps in the before stage.
- `gaps`: the list of gaps.
- Within each gap object:
  - `a`, `b`: the two concept names, sorted alphabetically; `a` sorts first.
  - `intersection`: the number of before-stage papers mentioning both concepts.
  - `union`: the number of before-stage papers mentioning either concept.
  - `together_by_year`: the co-occurrence count for each year from `corpus_first_year` through `corpus_last_year`, inclusive, in chronological order.

### Counts file

Path:

`counts/{dataset}-{before_start}-{before_end}-m{min_papers}-t{similarity_threshold}-j{max_jaccard}.{after_start}-{after_end}.json`

- `{after_start}` and `{after_end}` are the first and last years of the after stage.
- When the after stage is empty, use `{after_start}` equal to one year after the corpus's last year and `{after_end}` equal to the corpus's last year; all counts are then zero.
- The `gap_set_id` is the same as in the gaps file.

JSON shape:

```json
{
  "gap_set_id": "string",
  "dataset": "string",
  "first_year": integer,
  "last_year": integer,
  "counts": [
    {
      "a": "string",
      "b": "string",
      "count": integer
    }
  ]
}
```

Meanings of the keys:

- `gap_set_id`: the same value as in the gaps file.
- `dataset`: the dataset's name.
- `first_year`, `last_year`: the after stage's start and end years.
- `counts`: one object for every gap from the gaps file.
- Within each count object:
  - `a`, `b`: the same two concept names, in the same sorted order, as in the gaps file.
  - `count`: the after-stage co-occurrence count for that pair.

## Final rules

- All computations must be exact.
- The `gap_count` in the gaps file must be the number of gaps in the before stage.
- The `counts` file must contain every gap from the gaps file, even if its after-stage count is zero.
- Only pairs whose after-stage co-occurrence count is at least the minimum growth count are emerged gaps.
- If no gap emerges, the set of emerged gaps is empty, and that is a correct result.
- Do not include any pair that did not emerge, and do not list any emerged gap more than once.
- Use brief reasoning and then write the files. Do not try to compute large amounts by hand.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "gaps_at_cutoff": <a whole number: how many gaps there were from the corpus's first year to cutoff_year>,
  "emerged": [
    {
      "a": "<the pair's first concept, the one that sorts first>",
      "b": "<the pair's second concept, the one that sorts second>"
    }
  ]
}
```

Its fields:

- `gaps_at_cutoff` (whole number): How many gaps there were from the corpus's first year to cutoff_year
- `emerged` (list): Every gap at the cutoff studied together at least min_growth times after it
  - `a` (text): The pair's first concept, the one that sorts first
  - `b` (text): The pair's second concept, the one that sorts second

List `emerged` sorted by `a`, A to Z (plain character order, as Python's sorted() gives).
