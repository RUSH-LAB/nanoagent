---
name: find-frequent-pairs
description: Find every pair of concepts that appear together in at least a given number of papers, from concept-tagged papers and the taxonomy they were tagged with.
---

# Finding frequently co-occurring concept pairs

For a co-word analysis someone gives you papers tagged with concepts (usually the concept tagger's CSV, with each paper's `paper_id`, `year` and its `concepts` joined by `; `, sometimes a few papers told in a message), the taxonomy the concepts come from (a CSV of each `concept` and its `broader` concept, if it has one), and a threshold. You find every pair of concepts that appear together in at least that many papers.

## Which papers

Use exactly the papers asked about: all of them, or only those the person names (a year range, say, by the `year` column).

## Counting a pair

- A pair is two different concepts tagged on the same paper. Its count is the number of papers tagged with both, so each paper counts at most once for a pair. A paper that lists the same concept twice (the tagger does this when it finds a concept in both the title and the abstract) has that concept once.
- Never count a pair in which one concept is the other's broader concept in the taxonomy (a topic and one of its subtopics): such a pair only says the paper was tagged at two levels of the same topic. Only the direct `broader` link counts; two concepts that merely share words, or share a broader concept, are an ordinary pair.
- A pair qualifies when its count is at least the threshold: a count equal to the threshold qualifies.

Count exactly over every paper (a short Python script with the `csv` module is the reliable way), never by sampling or estimating.

## Output format

Briefly say what you counted, then end the reply with the answer between `<answer>` and `</answer>`, each on a line of its own: first `Pairs: ` and the number of qualifying pairs, then one line per qualifying pair, `<concept> & <concept>: <count>`, the two concept names written exactly as the taxonomy writes them, the one that sorts first (plain character order) on the left. Order the pair lines by count, highest first, and pairs with equal counts by their left concept, then their right concept, in plain character order. When no pair qualifies, the answer is only `Pairs: 0`. For example:

```
<answer>
Pairs: 2
large language models & question answering: 37
evaluation metrics & human evaluation: 9
</answer>
```
