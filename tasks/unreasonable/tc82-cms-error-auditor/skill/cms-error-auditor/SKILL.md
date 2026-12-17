---
name: cms-error-auditor
description: Audit a Count-Min Sketch's token estimates against exact counts from the raw capture shards it was built from, flagging underestimates and errors past epsilon times N.
---

# Audit Count-Min Sketch estimates against the raw shards

The person runs a Count-Min Sketch over captured social media posts and wants to know whether its numbers can be trusted. Their folder holds the sketch's config (`cms_config.json` or `cms_config.yaml`), `estimates.csv` with the counts the sketch reported, and the capture shards. Count every token exactly from the shards, the same way the sketch's ingest does, and check each estimate against the two guarantees a Count-Min Sketch gives. Leave every file as it is.

## The config

The config, JSON or YAML, holds:

- `epsilon`, `delta`, `width` and `depth`: the sketch's error parameters and its size;
- `normalization`: `lowercase`, `strip_urls`, `strip_mentions` and `skip_reposts` (each true or false), `min_token_length` (a whole number) and `stopwords` (a list of words);
- `shards`: the names of the shard files the sketch ingested;

and sometimes other keys (the sketch's name, when it was built, its hash seed), which play no part.

Only the shards that `shards` lists count. The folder may hold other capture files, a day captured after the sketch was built say; leave them out. If a listed shard is not in the folder, the audit can't be done: say which one is missing and give no answer.

## The shards

A shard is a capture file with one post per line:

```
[2026-11-02 14:03] @handle: the text of the post
```

The text is everything after the `: ` that follows the handle; the handle itself is not part of the text. Lines that start with `#` are notes the capture writes, blank lines are nothing, and any other line (a write cut off partway, say) is not a post. When `skip_reposts` is true, a post whose text starts with `RT @` is not ingested at all; quote posts (`QT @...`) are ingested like any other post.

## Tokenizing

The ingest turns a post's text into tokens in this order:

1. Make curly apostrophes (’ and ‘) plain (`'`).
2. If `strip_urls` is true, replace every link (`http://` or `https://` up to the next whitespace) with a space.
3. If `strip_mentions` is true, replace every @mention (`@` followed by letters, digits, underscores, dots and hyphens) with a space.
4. If `lowercase` is true, lowercase the text. Otherwise case is kept, and `Yinz` and `yinz` are different tokens.
5. Split into words. A word is a run of letters, digits and apostrophes; everything else (spaces, punctuation, `#`, `@`, hyphens, underscores, emoji) separates words. Drop apostrophes at the start or end of a word (`fixin'` is `fixin`, `y'all` stays `y'all`), and drop a word left empty.
6. Drop a word shorter than `min_token_length` characters, and a word that is in `stopwords` exactly as listed.

What is left are the post's tokens. The exact count c(x) of a token x is how many times it occurs among the tokens of all ingested posts, and N is the total number of those tokens, every occurrence counted.

## Checking the estimates

`estimates.csv` has a header and the columns `token` and `estimate` (a whole number), one row per token the person queried. Take ε as the config's `epsilon`. Only when the config has no `epsilon` at all, take ε = e / `width`, with e = 2.718281828459045; when it has one, use it as written even if `width` would give another. `delta` and `depth` play no part. The bound is ε·N, computed exactly, without rounding.

A row's token is stale when the ingest could never have produced it under this config: tokenizing the token as written, by the steps above, does not give back exactly that one token unchanged (a capitalized word when `lowercase` is on, a stopword, a two-word phrase, a word with a leading apostrophe). A stale row comes from an older config or a typo; it is reported but not checked.

For every other row, the error is the estimate minus the exact count. Its status is:

- `UNDER` when the error is negative: a Count-Min Sketch never underestimates;
- `OVER` when the error is greater than the bound (an error exactly equal to the bound is within it);
- `OK` otherwise.

A token that never occurs in the shards has exact count 0 and is checked like any other.

## Output format

End your reply with `<answer>`, then the lines below, then `</answer>`, each on a line of its own:

1. `Tokens: ` and N.
2. `Bound: ` and ε·N rounded to two decimal places, halves rounded up, always with two decimals (`Bound: 6.00`).
3. One line per row of `estimates.csv`, in the file's order, the token as written there, then `: `, then:
   - for a stale row, `STALE`, e.g. `Yinz: STALE`;
   - otherwise `exact ` and the exact count, `, estimate ` and the estimate, `, error ` and the error (with a minus sign when negative), `, ` and the status, e.g. `yinz: exact 12, estimate 14, error 2, OK`.
4. `Violations: ` and the number of rows that are `UNDER` or `OVER`.
5. `Stale: ` and the number of stale rows.
