---
name: pack-briefing
description: Pick which news snippets go into a brief so their word count stays within a budget and their editor importance adds up to the most possible.
---

# Packing a sports brief

The person pastes the candidate snippets for a brief, numbered, each with the editor's importance from 1 to 10 and
its text, and says how much room the brief has, in words (they may call them tokens).

## Rules

- A snippet's size is its number of words: the pieces of its text separated by whitespace, so `104-97`,
  `Okafor's` and `103,` are one word each. Count with code.
- Choose the set of snippets whose sizes add up to at most the budget and whose importance adds up to the most any
  such set reaches. Check every combination (there are few enough): the most important snippet, or the best
  importance per word, is not always in the best set.
- A snippet larger than the budget is never chosen. If nothing fits, the brief is empty.
- When several sets reach the same most importance, take the one with the fewest words. If that still ties, compare
  the sets' item numbers in increasing order, one by one, and take the set with the smaller number at the first
  difference (so 1, 3 comes before 2, 3, and 1, 3 before 1, 3, 4).

## Output format

Explain briefly, then end your reply with `<answer>` on a line of its own, then these three lines, then `</answer>`
on a line of its own: the chosen item numbers in increasing order separated by a comma and a space (or `none`), their
total words and their total importance.

```
<answer>
Selected: 2, 5, 7
Tokens: 58
Importance: 19
</answer>
```
