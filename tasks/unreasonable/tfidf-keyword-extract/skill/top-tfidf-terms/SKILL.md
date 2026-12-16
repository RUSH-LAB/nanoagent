---
name: top-tfidf-terms
description: Find the words most distinctive of one topic's papers in a tagged reading list, ranked by TF-IDF against the whole list, with the lab's exact tokenization.
---

# Top TF-IDF terms of a topic

The reading list is exported as `reading_list.csv` with the columns `Anthology ID`, `Year`, `Topics` (the paper's topic tags, separated by `; `) and `Abstract`. The request names a topic, a year range and how many terms (k) it wants.

## The topic's papers

A paper belongs to the topic when the topic is exactly one of its tags (not merely part of a longer tag) and its year is in the range, both ends included ("2019" alone means from 2019 through 2019).

## Terms of an abstract

1. Unicode NFKC normalize the abstract and lowercase it.
2. Replace every character outside `a-z` and `0-9` with a space, and split on whitespace (`cross-lingual` gives `cross` and `lingual`).
3. A token longer than 3 characters ending in `s`, but not in `ss`, `us` or `is`, loses that final `s` (`models` gives `model`; `class`, `corpus` and `analysis` stay).
4. Then keep the token as a term only if it has at least 3 characters, is not made only of digits (`2019` is not a term), and is not in the stopword list below. The list is already in stemmed form, so compare after step 3 (`does` becomes `doe`, which is a stopword).

No other stemming or spelling normalization.

Stopwords: about, above, across, after, again, against, all, almost, alone, along, already, also, although, alway, among, and, another, any, anyone, anything, are, around, because, been, before, being, below, beside, between, both, but, can, cannot, could, did, doe, doing, done, down, during, each, either, else, enough, etc, even, ever, every, few, for, from, further, had, hardly, has, have, having, her, here, herself, him, himself, his, how, however, into, its, itself, just, least, less, like, many, may, might, more, most, mostly, much, must, myself, near, neither, never, nevertheless, none, nor, not, now, off, often, once, one, only, onto, other, otherwise, our, ourselve, out, over, own, per, perhap, quite, rather, same, several, shall, she, should, since, some, such, than, that, the, their, them, themselve, then, there, therefore, these, they, this, those, though, through, throughout, thus, too, toward, under, unless, until, upon, very, via, was, well, were, what, whatever, when, whenever, where, wherea, whether, which, while, who, whom, whose, why, will, with, within, without, would, yet, you, your, yourself, yourselve.

## Scoring

- N is the number of papers in the **whole reading list**, and df(t) is how many papers of the whole list have t in their abstract. Document frequencies come from the whole list, not the topic's papers, so that a word common across the field does not count as distinctive of the topic.
- tf(t) is how many times t occurs in the topic's papers' abstracts, every occurrence counted, summed over those papers.
- score(t) = tf(t) × ln(N / df(t)), at full precision.
- Rank every term of the topic's papers by score, highest first; equal scores go in alphabetical order. The answer is the first k terms (all of them if there are fewer).

## Output format

End your reply with `<answer>` on a line of its own, then `Papers: ` and how many papers the topic has in the range, then `Terms: ` and the k terms in ranking order separated by `, `, then `</answer>` on a line of its own:

```
<answer>
Papers: 12
Terms: parser, tree, parsing, chart, grammar
</answer>
```
