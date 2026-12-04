---
name: match-pairs
description: Decides whether two web-shop offers are the same manufacturer product, from model and part/style numbers. Use it when asked to compare product offers and list matching pairs.
---

# Match pairs

## Task

You are given a batch of ten pairs of product offers from different web shops. For each pair, decide whether the two offers sell the same manufacturer product.

## Product identity

- Same manufacturer product means the same model and, where the offers give one, the same part or style number.
- If both offers give a part or style number, those numbers must match. If only one does, do not treat the missing number as a mismatch.
- A different model or version is a different product, even if the strings differ by only one letter or digit.
- An accessory offered on its own is a different product from the product it fits.
- A bundled extra such as a lens or memory card does not make the product different.
- Different wording, translation, or color names do not make it different.

## Deciding from the descriptions

- Extract the manufacturer, model, and any part or style number from each offer.
- Decide from those identifiers, not from the amount of wording the two titles share.
- Very similar titles can still be different models; very different titles can still be the same model.

## Grouping

- The ten pairs are reported in three groups: the first four pairs (p01 to p04), the next three (p05 to p07), and the last three (p08 to p10).
- For each group, list the slots of the pairs that are the same product, in slot order (p01 before p02). This can be none, some, or all of them; when none, give an empty list.
- Use the batch number exactly as given.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "batch": <a whole number: the batch number, as given>,
  "p01_p04": {
    "same": [
      "<one of p01, p02, p03, p04>"
    ]
  },
  "p05_p07": {
    "same": [
      "<one of p05, p06, p07>"
    ]
  },
  "p08_p10": {
    "same": [
      "<one of p08, p09, p10>"
    ]
  }
}
```

Its fields:

- `batch` (whole number): The batch number, as given
- `p01_p04` (object): Pairs p01 to p04
  - `same` (list): The slots of the pairs among these whose two offers are the same product; empty when none is
- `p05_p07` (object): Pairs p05 to p07
  - `same` (list): The slots of the pairs among these whose two offers are the same product; empty when none is
- `p08_p10` (object): Pairs p08 to p10
  - `same` (list): The slots of the pairs among these whose two offers are the same product; empty when none is
