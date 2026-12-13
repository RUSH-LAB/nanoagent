---
name: solve-ladder
description: Find the shortest word ladder between two four-letter words, changing one letter at a time, or show that none exists.
---

# Word ladders

The person gives two four-letter words and wants the shortest ladder from the first to the second.

## The dictionary

`dictionary.json`, beside this file, is the dictionary: a JSON list of the 3,903 four-letter words of the ENABLE
word list, in lowercase. A word counts only if it is in that list. Trust it even when a word looks obscure (a
shorter ladder often runs through one), and never use another word list.

## Rules

- A ladder starts with the first word and ends with the second, and every word in it is in the dictionary.
- Each word differs from the one before it in exactly one letter position; no letters are added, removed or moved.
- No word appears twice.
- If either of the person's two words is not in the dictionary, no ladder exists, however close a ladder through it would be.
- It has the fewest words possible. Any ladder of that length is right, even if the person mentions a longer one.
- Search with code, not by eye: a breadth-first search from the first word, whose neighbours are the dictionary words
  one letter away, reaches the second word along a shortest ladder. If the search runs out of words first, no ladder
  exists.

## Output format

Explain briefly, then end your reply with `<answer>` on a line of its own, the ladder one word per line from the
first word to the second (or the single line `No ladder` when none exists), then `</answer>` on a line of its own:

```
<answer>
cold
cord
card
ward
warm
</answer>
```
