---
name: backtest-concept-gaps
description: Backtest research gaps in a concept tagger's output, find the gaps that existed by a cutoff year using only papers up to it, and which of them were later studied together.
---

# Backtest research gaps

A research gap is a pair of concepts that are each well studied and close in meaning, yet rarely studied together.
A backtest asks whether gaps found at some past year then closed: judge the gaps only from the papers published up
to a cutoff year, then count how often each gap's two concepts appear in the same papers after it.

The input is a concept tagger's output, `concepts.jsonl`: one JSON object per line with `concept` (its name),
`embedding` (a list of integers, the concept's embedding vector) and `papers` (the IDs of the papers that mention
it), and `papers.csv`, with columns `paper_id` and `year`, the year each paper was published. The person gives the
cutoff year, the fewest papers a concept needs, the least cosine similarity that counts as close, the most paper
overlap (Jaccard) that counts as rare, and the fewest joint papers after the cutoff that count as the gap closing.

Decide everything exactly. The embeddings are integers and the settings are decimals, so compare in whole numbers
and fractions, never in rounded floating point; a value exactly at a setting counts as meeting it.

## The two periods

- **Before**: from the first year in `papers.csv` up to and including the cutoff year. The cutoff year belongs here.
- **After**: from the year after the cutoff to the last year in `papers.csv`. If the cutoff is the last year, this
  period is empty and no gap closed.

## The gaps at the cutoff

Use only each concept's papers from the before period.

1. **Well covered**: a concept counts only if at least the given number of its papers are from the before period.
   Papers from later years never count toward this.
2. **Close in meaning**: for two concepts with embeddings `u` and `v`, let `d` be their dot product and `|u|²`,
   `|v|²` the sums of their squared entries. They are close when `d` is 0 or more and `d²` is at least
   `t² × |u|² × |v|²`, where `t` is the cosine setting. This is "cosine at least `t`" without square roots.
3. **Not nested**: a pair is left out when one name sits inside the other as whole words, such as `translation` and
   `machine translation`, because one concept is then a kind of the other. Compare names after normalizing each:
   lowercase it, turn every character other than `a`-`z` and `0`-`9` into a space, split into words, and drop a
   final `s` from any word longer than 3 characters unless the word ends in `ss`, `us` or `is`. One name is nested
   in the other when its normalized words appear, in order and side by side, among the other's normalized words.
4. **Rarely together**: for the two concepts' before-period papers `A` and `B`, the Jaccard similarity is the
   number of papers in both divided by the number in either. The pair is a gap when that is at most the Jaccard
   setting.

A gap is a pair of two different concepts that meets rules 1, 2 and 4 and is not left out by rule 3.

## Which gaps closed

A gap closed when at least the given number of papers from the after period mention both of its concepts. A paper
from the cutoff year itself never counts here.

## Output format

End your reply with `<answer>` on a line of its own, then `Gaps: ` and the number of gaps at the cutoff, then one
line per gap that closed, then `</answer>` on a line of its own. Each gap line is the two concept names exactly as
`concepts.jsonl` writes them, joined by ` | `, the name that sorts first on the left. Sort the lines in plain
character order, as Python sorts strings. For example:

```
<answer>
Gaps: 6
active learning | curriculum learning
dependency parsing | semantic role labeling
</answer>
```

When no gap closed, the line after `Gaps:` is `none`.
