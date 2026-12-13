---
name: venn-regions
description: Sort a tagged list of papers into the seven regions of a three-circle Venn diagram of three tags, to show where research overlaps and where it is missing.
---

# Placing papers in a three-circle Venn diagram

A researcher keeps a list of papers (`papers.csv`), one row per paper with its id in `Paper` and its tags in `Tags`, separated by `;`. They name three tags, A, B and C, in an order, and want to know which papers fall in each region of the Venn diagram of those tags.

## Which tags a paper has

A paper has a tag only if that exact tag, the whole string, is among its tags. Tags are never matched loosely: `language model` is not `large language model`, `llm` is not `llms`, and a tag inside a longer one does not count. However similar two tag names look, they are different tags.

## The regions

Each paper with at least one of A, B and C goes into exactly one region, decided by which of the three it has:

- only A, only B or only C;
- A and B but not C, A and C but not B, or B and C but not A;
- all three.

A paper with none of the three is in no region and is left out. Regions are named by A, B and C in the order the person gave them, never in alphabetical order.

## Output format

End your reply with seven lines between `<answer>` and `</answer>`, in this order, with A, B and C replaced by the three tags exactly as they are written in the sheet, in the person's order:

```
<answer>
A only: <ids>
B only: <ids>
C only: <ids>
A and B only: <ids>
A and C only: <ids>
B and C only: <ids>
all three: <ids>
</answer>
```

`<ids>` is the region's paper ids, exactly as in the `Paper` column, separated by `, `, in the order the sheet lists them. Write `none` for an empty region. For example, with the tags nlp, speech and vision: `nlp and speech only: 1303.5778, 2212.04356`.
