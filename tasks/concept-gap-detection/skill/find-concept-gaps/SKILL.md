---
name: find-concept-gaps
description: Find research gaps in a concept tagger's output, pairs of well-covered concepts that are close in meaning but rarely appear in the same papers.
---

# Find research gaps between concepts

A research gap is a pair of concepts that are each well studied and close in meaning, yet rarely studied together.
The input is a concept tagger's output, `concepts.jsonl`: one JSON object per line with `concept` (its name),
`embedding` (a list of integers, the concept's embedding vector) and `papers` (the IDs of the papers that mention
it). The person gives three settings: the fewest papers a concept needs, the least cosine similarity that counts as
close, and the most paper overlap (Jaccard) that counts as rare.

Decide everything exactly. The embeddings are integers and the settings are decimals, so compare in whole numbers
and fractions, never in rounded floating point; a value exactly at a setting counts as meeting it.

## The rules

1. **Well covered**: a concept counts only if at least the given number of papers mention it.
2. **Close in meaning**: for two well-covered concepts with embeddings `u` and `v`, let `d` be their dot product and
   `|u|²`, `|v|²` the sums of their squared entries. They are close when `d` is 0 or more and `d²` is at least
   `t² × |u|² × |v|²`, where `t` is the cosine setting. This is "cosine at least `t`" without square roots.
3. **Not nested**: a pair is left out when one name sits inside the other as whole words, such as `translation` and
   `machine translation`, because one concept is then a kind of the other. Compare names after normalizing each:
   lowercase it, turn every character other than `a`-`z` and `0`-`9` into a space, split into words, and drop a
   final `s` from any word longer than 3 characters unless the word ends in `ss`, `us` or `is`. One name is nested
   in the other when its normalized words appear, in order and side by side, among the other's normalized words.
   So `knowledge graphs` is nested in `knowledge graph embedding`, and `speech translation` in
   `speech-to-speech translation`.
4. **Rarely together**: for the papers `A` and `B` of the two concepts, the Jaccard similarity is the number of
   papers in both divided by the number of papers in either. The pair is a gap when that is at most the Jaccard
   setting.

A gap is a pair of two different concepts that meets rules 1, 2 and 4 and is not left out by rule 3.

## Output format

End your reply with `<answer>` on a line of its own, then one line per gap, then `</answer>` on a line of its own.
Each line is the two concept names exactly as `concepts.jsonl` writes them, joined by ` | `, the name that sorts
first on the left. Sort the lines. Sort in plain character order, as Python sorts strings, which puts capital
letters before lower case. For example:

```
<answer>
active learning | curriculum learning
dependency parsing | semantic role labeling
</answer>
```

When there is no gap, the only line is `none`.
