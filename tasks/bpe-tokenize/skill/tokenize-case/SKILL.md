---
name: tokenize-case
description: Tokenize a text by hand with a byte-pair encoding (BPE) tokenizer saved as a Hugging Face tokenizer.json, giving every token and its id.
---

# Tokenize text with a BPE tokenizer.json

The tokenizer is a Hugging Face `tokenizer.json` whose `model` is BPE and whose pre-tokenizer is Metaspace with the
word-start mark `▁` (U+2581). Everything needed is under `model`: `merges`, the merge rules in rank order (the first
is rank 1, the next rank 2, and so on; each is a pair, written as a two-item list or as one string `"left right"`),
`vocab`, each token's id, and `unk_token`, the token that stands for anything the vocabulary lacks. Read the file
itself; do not assume a library is installed.

## The steps

1. Split the text into words at the spaces. Spaces give no token.
2. Write each word as symbols: the word-start mark `▁`, then each character of the word, in order, exactly as
   written (upper and lower case are different characters). "low" is `▁`, `l`, `o`, `w`.
3. Merge each word on its own, in rounds. In each round, look at every pair of adjacent symbols in the word and
   take the pair whose merge rule has the smallest rank; a pair with no rule never merges. Join every occurrence of
   that pair into one symbol, scanning left to right without overlap (so `a a a` under the rule `a a` becomes
   `aa a`). Repeat until no adjacent pair has a rule.
   - The rank decides, not position in the word and not the length of the result: never pick the longest
     vocabulary entry that fits, and never merge the first pair that has a rule just because it comes first.
4. The text's tokens are every word's final symbols, word after word, in the text's order.
5. Give each token its id from `vocab`. A token the vocabulary lacks (such as a character the tokenizer never saw)
   is written as the `unk_token` with that token's id, one for each such symbol. Never drop it.

## Output format

End your reply with `<answer>` on a line of its own, then one line per token, in order, then `</answer>` on a line
of its own. Each line is the token, a space, and its id, for example `▁cat 7` or `<unk> 0`.
