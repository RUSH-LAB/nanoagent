---
name: pack-briefing
description: Pick which news snippets go into a brief so their word count stays within a budget and their editor importance adds up to the most possible.
---

# Pack a briefing

You get candidate snippets, each with an id (like `s01`), an importance from 1 to 10 and its text, and a budget in tokens.

## Rules

- A snippet's size in tokens is its number of words: the pieces of its text separated by whitespace (so `104-97` and `Okafor's` are one word each). Count them exactly, with code if you can.
- Choose a set of snippets whose sizes add up to at most the budget and whose importance adds up to the most any such set can reach. Check every combination (there are few enough to try them all): the most important snippet, or the best importance per word, is not always in the best set.
- A snippet larger than the budget can never be chosen. With a budget of 0, choose nothing.
- When several sets reach the same most importance, take the one with the fewest tokens. If that still ties, take the set whose ids, sorted and joined with commas (`s01,s03`), come first in A to Z order.

## The reply

End the reply with these three lines: the chosen ids in id order separated by commas (or `none`), their total tokens and their total importance.

```
Selected: s02, s05, s07
Tokens: 58
Importance: 19
```
