---
name: dedup-stories
description: Find the stories in a newsroom export that are near-duplicate copies of an earlier story, by word-shingle Jaccard similarity with the same numbers, and say which story each copies.
---

# Find duplicate stories

## The export

The CMS exports one row per story: `Story ID`, `Published (UTC)`, `Source`, `Text`. Put the stories in publication order: by published time, then by story ID.

## Similarity

- A story's words are its runs of letters and digits, lower-cased (`104-97` is the two words `104` and `97`).
- Its shingles are the set of runs of `k` consecutive words, `k` being the shingle size the person gives. A text of `k` words or fewer is one shingle.
- Two stories' similarity is the Jaccard index of their shingle sets: shared shingles over all distinct shingles, in percent.

## Duplicates

A later story and an earlier one are a **near-duplicate pair** when both hold:

1. their similarity is at least the threshold (exactly at it counts);
2. their texts hold the same set of numbers (runs of digits). A changed score, date or stat means an update, not a copy.

A story is **redundant** when it makes a near-duplicate pair with at least one earlier story, counting earlier stories that are themselves copies. It copies the **earliest** such story in publication order, even if a later one is more similar. Every other story is kept.

## Output format

End your reply with `<answer>`, then one line per redundant story in publication order, then `</answer>`, each on a line of its own: `<story ID>: duplicate of <story ID>`. When no story is redundant, the only line is `Duplicates: none`.

```
<answer>
r02: duplicate of r01
r06: duplicate of r01
</answer>
```
