---
name: habitual-be-tabulator
description: Tally dialect marker occurrences (habitual be, negative concord and the like) per speaker and per file in conversation transcripts, using a marker sheet, and flag frequent users.
---

# Tally dialect markers in transcripts

The person has a folder holding their marker sheet, `markers.csv`, and one or more transcripts of recorded conversations (interviews, group talks, podcasts). They ask how often the speakers use some or all of the markers on the sheet, and which speakers use them at least some number of times. Read every transcript in the folder; leave every file as it is.

## The marker sheet

`markers.csv` has a header and the columns `marker`, `pattern`, `not_after` and `example`. Each row is one way a marker shows up; a marker can have several rows. `example` is only a reminder for the people coding by hand and plays no part in the count.

The person names markers in their own words ("habitual be", "the double modals", "all of them"); count the sheet's markers they mean, under the sheet's `marker` names.

`pattern` is a run of word slots separated by spaces, matched against consecutive words of a turn. A slot lists the words it accepts, separated by `/`. A word written `*ing` stands for any word that ends in `ing` and is longer than it (`working`, `bring`, but not `ing` itself), and likewise for any other ending after the `*`; a lone `*` is any one word. So `be *ing/*in` matches `be working` and `be trippin`, and `don't * nothing` matches `don't have nothing`.

`not_after` lists words separated by `/`, often blank. A match does not count when the word just before its first word, in the same turn, is one of them: with `will/can` there, `can I be honest` and `will they be home` are not habitual be. A match at the start of a turn has no word before it and counts.

## The transcripts

Every file in the folder other than `markers.csv` is a transcript. Lines starting with `#` are header notes, and blank lines are nothing; every other line is one speaker turn:

```
[00:03:41] P07: my grandmother be cooking for the whole street on Sundays
```

The speaker's ID is what stands between the timestamp and the colon. The same ID in several files is the same person. IDs starting with `INT` are interviewers: their turns are never counted, and they are not speakers in the tally.

Before matching, take out of each turn:

- everything in parentheses, with the parentheses: transcriber notes such as `(laughs)` or `(inaudible)`;
- everything in double quotes, with the quote marks: speech the speaker is reporting from someone else is not their own grammar. A quote opens at `"` or `“` and closes at the next `"` or `”`; a quote that never closes runs to the end of the turn.

## Matching

Make curly apostrophes (’ and ‘) plain (`'`) and ignore case, in the turns and on the sheet alike. Split what is left of a turn into words: a word is a run of letters, digits and apostrophes, everything else separates words (punctuation does not stop a match), and an apostrophe at the start or end of a word is dropped, so `workin'` is `workin` and `y'all` stays `y'all`.

A marker occurs wherever one of its rows matches and is not excluded by that row's `not_after`. Matches of one marker that share a word are one occurrence, so `they be working` is one habitual be even when one row matches `they be` and another `be working`. Matches of different markers are counted for each marker. A turn can hold several occurrences.

A speaker's total is the sum of their occurrences of the markers asked for, over all files. A speaker is flagged when that total meets or exceeds the number the person gives.

## Output format

End your reply with `<answer>`, then the lines below, then `</answer>`, each on a line of its own.

1. One line per transcript and speaker with at least one turn in it, ordered by file name and then by speaker ID (as text): the file's name, a space, the speaker ID, a space, and the number of occurrences of the asked markers in that speaker's turns in that file, `0` included. For example `atl-session-03.txt P07 4`.
2. One line per speaker, ordered by speaker ID: the ID, a colon, a space, then each asked marker in the order the sheet first lists it as its `marker` name, a space and the speaker's count of it over all files, separated by `, `, then `, total ` and their total. For example `P07: habitual be 3, negative concord 2, total 5`.
3. `Flagged: ` and the flagged speakers' IDs in ID order, separated by `, `, or `Flagged: none`.
