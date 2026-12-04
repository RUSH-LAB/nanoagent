---
name: solve-ladder
description: Finds the shortest word ladder between two four-letter words, or reports that none exists. Use when asked to connect two words by changing one letter at a time.
---

## The dictionary

`dictionary.json`, in this skill's folder, is the dictionary: a JSON list of the 3,903 four-letter words of the ENABLE word list, all lowercase. A word is valid only if it is in that list; trust it even when a word seems uncommon, and never use another word list.

## Ladder rules

- A ladder is a list of words that starts with the start word and ends with the end word.
- Each word differs from the one before it in exactly one letter position. No letters are added, removed, or rearranged.
- Every word, including both ends, is in the dictionary.
- No word appears more than once.
- The ladder must have the fewest words possible. Any ladder that keeps these rules and is as short as possible is accepted.

## How to search

Search the dictionary with a short script; do not guess. A breadth-first search from the start word, where the neighbours of a word are the dictionary words differing from it in exactly one position, reaches the end word first along a shortest ladder. Record which word led to each word found, then follow those links back from the end word. If the search runs out of words without reaching the end word, no ladder exists.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "solvable": <true or false: whether a ladder from the start word to the end word exists>,
  "ladder": [
    "<start word>",
    "<next word>",
    "...",
    "<end word>"
  ]
}
```

- `solvable` is true when a ladder exists, false otherwise.
- `ladder` is a shortest ladder, from the start word to the end word, in lowercase. When no ladder exists, `solvable` is false and `ladder` is the empty list `[]`.
