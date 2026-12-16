---
name: dialect-corpus-filter
description: Pull the original social media posts that use an active regional dialect term from a dialect lexicon, out of a folder of captured post streams.
---

# Filter captured posts for dialect terms

The person has a folder holding their dialect lexicon, `lexicon.csv`, and one or more plain text files of captured posts. They ask for the posts that use the terms of one or more regions (or of every region in the lexicon), and sometimes only one category of term ("just the pronouns"). Read every post file in the folder; leave every file as it is.

## The lexicon

`lexicon.csv` has a header and the columns `term`, `region`, `category` and `status`, one row per term and region. A term counts only when its row has the region the person asked for, the category they asked for if they named one, and the status `active` (in any capitalization, spaces around it ignored). Anything else in `status` (`inactive`, blank) means the row does not count. The status belongs to the row, not the word: a term that is active for one region and inactive for another counts only for the region where it is active.

The person names regions and categories in their own words ("Philly", "the South", "pronouns"); use the lexicon's matching `region` and `category` values.

## The post files

Every file in the folder other than `lexicon.csv` is a capture file. The capture writes one post per line:

```
[2026-11-02 14:03] @handle: the text of the post
```

Lines that start with `#` are notes the capture writes (when it starts or restarts), and blank lines are just that; neither is a post. A post's line number is its line's place in the file, counting every line from 1, notes and blank lines included.

A repost's text starts with `RT @` and a quote post's text starts with `QT @`. Skip both, even when the person added words of their own to a quote: we only count what people wrote themselves. `RT` or `QT` anywhere later in the text doesn't make a post a repost.

## Matching a term

Match words, not substrings:

1. Make curly apostrophes (’ and ‘) plain (`'`), and ignore case.
2. Remove every link (`http://` or `https://` up to the next space) and every @mention (`@` followed by letters, digits, underscores, dots and hyphens). Handles and links are not anybody's speech.
3. Split what is left into words. A word is a run of letters, digits and apostrophes; everything else (spaces, punctuation, `#`, hyphens, underscores, emoji) separates words. Drop apostrophes at the start or end of a word, so `fixin'` is the word `fixin` and `'yinz'` is `yinz`, while `y'all` stays `y'all`.
4. Split the lexicon term into words the same way. The term is in the post when its words appear in the post's words, one after another in that order.

Only exact words count: a plural or another form (`jawns` for `jawn`, `fixing` for `fixin`) is not a match unless the lexicon lists it as its own term. A post can match several terms, and a term that contains another (`all y'all` and `y'all`) matches both.

## Output format

End your reply with `<answer>`, then the lines below, then `</answer>`, each on a line of its own.

One line per matching post, ordered by file name and then by line number: the file's name, a colon, the post's line number, a space, the author's handle with its `@`, a space, and the terms it matched as written in the lexicon, in lexicon row order, separated by `, `. A term listed in several rows that count appears once, in the place of the first of those rows; a row that doesn't count (another region, inactive) doesn't place it. For example `stream-2026-11-02.txt:7 @burghbaby yinz, n'at`.

Then `Matches: ` and the number of matching posts. When nothing matches, the block holds only `Matches: 0`.
