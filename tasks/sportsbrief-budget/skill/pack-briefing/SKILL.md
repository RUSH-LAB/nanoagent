---
name: pack-briefing
description: Pick which news snippets go into a brief so their word count stays within a budget and their editor importance adds up to the most possible.
---

# Packing a sports brief

The person gives you candidate snippets for a brief, each with an id (like `s01`), the editor's importance from 1 to
10 and its text, in a file (CSV or JSON) or in the message, and the room the brief has, in tokens (words).

## Rules

- A snippet's size is its number of words: the pieces of its text separated by whitespace, so `104-97`,
  `Okafor's` and `103,` are one word each. Count with code.
- Choose the set of snippets whose sizes add up to at most the budget and whose importance adds up to the most any
  such set reaches. Check every combination (there are few enough): the most important snippet, or the best
  importance per word, is not always in the best set.
- A snippet larger than the budget is never chosen. If nothing fits, the brief is empty.
- When several sets reach the same most importance, take the one with the fewest words. If that still ties, take
  the set whose ids, sorted and joined with commas (`s01,s03`), come first in A to Z order.

## Output format

Explain briefly, then end your reply with `<answer>` on a line of its own, then these three lines, then `</answer>`
on a line of its own: the chosen ids in id order separated by a comma and a space (or `none`), their total words
and their total importance.

```
<answer>
Selected: s02, s05, s07
Tokens: 58
Importance: 19
</answer>
```
