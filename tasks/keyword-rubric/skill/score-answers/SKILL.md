---
name: score-answers
description: Score short written answers against a keyword rubric of equally weighted phrase groups, on a 1 to 4 scale.
---

# Score answers with a keyword rubric

A rubric is a list of keyword groups, all weighted equally. Each group has one or more alternatives. An alternative has phrases that must all appear ("all of") and phrases that must not appear ("none of", often empty). A teacher may describe the rubric in words ("`collision` or `collisions`, but neither counts if the answer also says `can't happen`" is one group of two alternatives, each with `can't happen` as a "none of" phrase) or give it as a JSON export: a list of groups, each `{"alternatives": [{"all_of": [...], "none_of": [...]}, ...]}`. Score in code, not by eye.

## Matching

1. Normalize the answer and every phrase the same way: Unicode NFKC normalization, then case folding (full case folding, so `ß` matches `ss`), then every run of whitespace (spaces, tabs, newlines) collapsed to one space and the ends trimmed. Nothing else changes: punctuation stays, and accents are not removed, so `cafe` does not match `café`.
2. A phrase occurs in an answer when its normalized text appears in the normalized answer with no word character (a letter, digit or underscore) right before it or right after it. So `stack` matches in `call-stack` and `stack.` but not in `stacks` or `call_stack`, `push` does not match `pushed`, and `call stack` does not match `call-stack`.
3. An alternative matches when every one of its "all of" phrases occurs and none of its "none of" phrases occurs.
4. A group matches when at least one of its alternatives matches. Each group counts once, however many alternatives match.

## Score

score = 1 + 3 × (matched groups) / (number of groups)

An empty answer, or one that matches nothing, scores 1; one that matches every group scores 4.

## Output format

End your reply with the scores inside `<answer>` and `</answer>`: one line per answer, every answer included, in the order the answers were given, each written `student: score`, for example `Jordan: 3.25`. The student is their id or name exactly as given. The score is its exact value as a plain decimal, not rounded (`2.5`, `3.625`, `4`). Nothing else goes inside the block.
