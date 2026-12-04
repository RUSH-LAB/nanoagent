---
name: tokenize-case
description: Splits text into words, encodes them with byte-pair rules, and returns each token's id, replacing missing entries with an unknown placeholder. Use it for BPE tokenization tasks.
---

# Tokenize case

## Job

Tokenize a given text with byte-pair encoding (BPE). The text, the merge rules in rank order, the vocabulary of token ids, and the case's unknown-token placeholder are supplied in the message.

## Steps

1. Split the text into words. A word is a maximal run of characters other than the space. Spaces themselves give no token, however many there are, whether leading, trailing, or repeated.
2. Write each word as its symbols: the word-start mark ▁ (U+2581), then each character of the word, in order.
3. Merge each word independently. In each round, look at adjacent symbol pairs within that word. Take the pair with the smallest rank in the merge rules (rank 1 before rank 2, and so on). Join every occurrence of that pair into one symbol, scanning left to right without overlap. Stop when no adjacent pair has a rule.
4. The text's tokens are every word's final symbols, word after word in the original text order.
5. For each token, find its id in the case's vocabulary. If the token is missing, replace it with the unknown-token placeholder and use that placeholder's id. Otherwise keep the token symbol and the id exactly as produced.

## Conventions

- The word-start mark is part of the written symbol, not a separator.
- Merge rules apply only within a word; never merge symbols across spaces.
- When the chosen pair occurs more than once, merge all its occurrences in the same round; touching occurrences become two separate merged symbols, not one longer one.
- Copy symbols and ids exactly as they were produced.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "tokens": [
    "<string>"
  ],
  "ids": [
    <a whole number: integer>
  ]
}
```

Its fields:

- `tokens` (list): The text's tokens in order, the unk token for a symbol the vocabulary does not hold
- `ids` (list): Each token's id, in the same order
