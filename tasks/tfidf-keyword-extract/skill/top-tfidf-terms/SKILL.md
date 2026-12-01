---
name: top-tfidf-terms
description: Ranks a topic's most distinctive abstract terms by TF-IDF using whole-collection document frequencies. Use it when asked which words characterize a concept's papers in a year range.
---

# Top tfidf terms

## Job

For the described case, find the topic's papers, tokenize their abstracts, compute TF-IDF from the whole collection, rank the terms, take the first k terms, and count the topic's papers. Also write the two supporting JSON files described below. Use a shell or Python if helpful, and compute everything from the collection given in the message.

## Identify the topic

- Use the concept exactly as given.
- Select the papers whose publication year is within the year range, inclusive, and whose concept set contains that concept.
- Keep the selected papers in dataset order.
- If the concept has no paper in the year range, the selection is empty.

## Tokenization

Tokenize each abstract by these exact rules:

- Unicode NFKC normalize the abstract.
- Lowercase it.
- Replace every character outside `a-z` and `0-9` with a space.
- Split on whitespace.
- For each token longer than 3 characters that ends in `s`, but not in `ss`, `us`, or `is`, remove the final `s`.
- A term is a resulting token of at least 3 characters, not made only of digits, and not in the stopword list below.
- Compare the stemmed token directly with the stopword list.
- Do not apply any other stemming, lemmatization, or spelling normalization.

Fixed behavior examples: `cross-lingual` becomes `cross lingual`; `models` becomes `model`; `class`, `bus` and `analysis` keep their final `s`; all-digit tokens such as `2019` are not terms.

### Stopword list

This list is already in normalized form, so match the stemmed token exactly.

`about, above, across, after, again, against, all, almost, alone, along, already, also, although, alway, among, and, another, any, anyone, anything, are, around, because, been, before, being, below, beside, between, both, but, can, cannot, could, did, doe, doing, done, down, during, each, either, else, enough, etc, even, ever, every, few, for, from, further, had, hardly, has, have, having, her, here, herself, him, himself, his, how, however, into, its, itself, just, least, less, like, many, may, might, more, most, mostly, much, must, myself, near, neither, never, nevertheless, none, nor, not, now, off, often, once, one, only, onto, other, otherwise, our, ourselve, out, over, own, per, perhap, quite, rather, same, several, shall, she, should, since, some, such, than, that, the, their, them, themselve, then, there, therefore, these, they, this, those, though, through, throughout, thus, too, toward, under, unless, until, upon, very, via, was, well, were, what, whatever, when, whenever, where, wherea, whether, which, while, who, whom, whose, why, will, with, within, without, would, yet, you, your, yourself, yourselve`

## Scoring

- Let N be the number of papers in the whole collection.
- For each term t, df(t) is the number of papers in the whole collection whose abstract contains t at least once. Count over the whole collection, not the topic's papers alone.
- For each term t, tf(t) is the total number of times t occurs in the topic's papers' abstracts, summed over those papers.
- score(t) = tf(t) * ln(N / df(t)).
- Rank all distinct terms of the topic's papers by score, highest first.
- Break ties by term in alphabetical order, using ordinary lowercase lexicographic order.
- Use full-precision scores for ranking; do not round before ordering.
- The requested terms are the first k terms of this ranking, or all terms if the topic has fewer than k distinct terms.
- A term in every collection paper has score 0 and is still in the ranking.

## Supporting files

Write both supporting files as compact JSON, with no spaces after `:` or `,`, and with one trailing newline. Create the `selections/` and `rankings/` directories if needed.

### Selection file

- Path: `selections/<paper_set_id>.json`
- `paper_set_id` is `<dataset>-c<concept-index>-<first_year>-<last_year>`, where the concept index is the 0-based position of the concept in the dataset's vocabulary.
- The JSON object has exactly these keys:
  - `paper_set_id`: that id
  - `dataset`: the dataset name
  - `concept`: the exact concept string
  - `first_year`: the first year of the range
  - `last_year`: the last year of the range
  - `paper_ids`: the selected paper ids in dataset order, or `[]` if none

### Ranking file

- Path: `rankings/<ranking_id>.json`
- `ranking_id` is `<paper_set_id>-collection`.
- The JSON object has exactly these keys:
  - `ranking_id`: that id
  - `paper_set_id`: the same value as in the selection file
  - `idf_scope`: `"collection"`
  - `selected_papers`: the number of selected papers
  - `scope_papers`: N, the size of the whole collection
  - `returned`: the requested number k
  - `terms`: every distinct term of the selected papers in the ranking order, as `[term, tf, df]`; `tf` is summed over selected papers and `df` is counted over the whole collection. This is all terms, not only the first k. Use `[]` if no papers are selected.

Ensure `selected_papers` equals the length of `paper_ids`.


## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "terms": [
    "<string>"
  ],
  "papers": <a whole number: how many papers the topic's selection holds>
}
```

Its fields:

- `terms` (list): the first k terms of the ranking, in ranking order
- `papers` (whole number): How many papers the topic's selection holds
