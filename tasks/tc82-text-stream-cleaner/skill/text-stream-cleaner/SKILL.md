---
name: text-stream-cleaner
description: Run the configured cleaning pipeline over captured social media stream shards, keeping protected dialect terms, and report each shard's token reduction.
---

# Clean captured stream shards

The person has a folder holding their pipeline config, `pipeline_config.json`, the stopword list and protected-terms list it names, and the captured stream shards. They want the shards cleaned exactly as the config says, before the frequency analysis, and want to know how much each shard shrank. Leave every file that was in the folder as it is.

## The config

`pipeline_config.json` is a JSON object with these keys:

- `shards`: the shard files to clean, in the order to report them. Other files in the folder, old shards included, are left alone.
- `output_dir`: the folder, relative to the config's folder, to write the cleaned shards into (make it if it is missing).
- `stopwords` and `protected_terms`: the names of the two word lists in the folder.
- `contractions`: an object mapping a contraction to its expansion, such as `"don't": "do not"`.
- `drop_reposts`: `true` or `false`.
- `steps`: the names of the cleaning steps to run, in the order to run them. A step not in the list does not run, and the order matters: run them in exactly that order, even when another order looks better.

## The word lists

Both lists hold one word per line. Spaces around a word are ignored, and blank lines and lines starting with `#` are not words. Words are compared ignoring case everywhere below.

A protected term is a dialect word the analysis needs, such as `y'all` or habitual `be`. A token that is a protected term is never expanded and never removed as a stopword, even when the contractions or the stopword list have it.

## The shards

The capture writes one post per line:

```
[2026-11-02 14:03] @handle: the text of the post
```

Lines starting with `#` are notes the capture writes, and blank lines are nothing; neither is a post. A post's text is everything after the first `: ` following the handle. Every post of a listed shard is one post of that shard.

When `drop_reposts` is `true`, a post whose text starts with exactly `RT @` (capitals, as written) is a repost and is dropped whole, wherever the steps stand. Its tokens still count among the shard's tokens before cleaning.

## The steps

Each step changes a post's text as the earlier steps left it. A token is a run of characters between whitespace, compared whole, punctuation and all: `don't,` is not `don't`.

- `strip_urls`: delete every `http://` or `https://` (in any case) and everything after it up to the next whitespace.
- `strip_mentions`: delete every `@` followed by one or more letters A to Z (either case), digits or underscores, along with them. An `@` with none of them after it stays.
- `strip_hashtags`: delete every `#` followed by one or more letters A to Z, digits or underscores, along with them.
- `unhash`: delete the `#` of every such hashtag and keep its word.
- `normalize_quotes`: turn the curly apostrophes `’` and `‘` into `'`, and the curly quotes `“` and `”` into `"`.
- `lowercase`: lowercase the whole text.
- `strip_punctuation`: turn every character that is not a letter, a digit (as Python's `str.isalnum` counts them), a straight apostrophe `'` or whitespace into a space. Curly apostrophes are not straight ones, so without `normalize_quotes` first, `ain’t` becomes the two tokens `ain` and `t`.
- `expand_contractions`: replace every token found in `contractions` (ignoring case) with its expansion as written there, unless the token is protected.
- `remove_stopwords`: remove every token in the stopword list, unless it is protected.

After the last step, the post's cleaned text is its tokens joined by single spaces. A post left with no tokens is dropped.

## Counting

A shard's posts are all its posts, and its kept posts those that are written to its cleaned shard. Its tokens before are the tokens of all its posts' original text, reposts included, and its tokens after those of its cleaned shard. The reduction is the share of tokens before that is gone, `(before - after) / before`, as a percentage with one decimal, halves rounded up (`12.25` is `12.3`); a shard with no tokens before has `0.0`. The total adds up the posts, kept posts and tokens of all listed shards and takes the reduction of those sums.

## Output format

For every shard in `shards`, write `<output_dir>/<shard's file name>`: one line per kept post, in the shard's order, holding its cleaned text and nothing else, each line ending with a newline. A shard with no kept posts gets an empty file. Every file that was in the folder stays exactly as it was.

End your reply with `<answer>`, then the lines below, then `</answer>`, each on a line of its own:

1. One line per shard, in the order of `shards`: the shard's file name, `: `, then `<posts> posts, <kept> kept, <before> tokens to <after>, <reduction>% fewer`. For example `stream-2026-11-02.txt: 14 posts, 12 kept, 187 tokens to 74, 60.4% fewer`.
2. The same for the total, starting `Total: `. For example `Total: 40 posts, 35 kept, 520 tokens to 210, 59.6% fewer`.
