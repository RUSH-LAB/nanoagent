---
name: word-search-key
description: Make the answer key for a word search puzzle, giving where each word bank word starts and ends and which way it runs, or that it is not in the grid.
---

# Making a word search answer key

A teacher or puzzle maker attaches a word search printout: a title, the grid as capital letters separated by spaces, one line per row, then `WORD BANK` and the words. Find every bank word in the grid.

## Positions and directions

- Rows are counted from the top and columns from the left, both starting at **1**.
- A word runs in a straight line in one of eight directions, named like a map with north at the top of the page: `N` (up), `NE`, `E` (left to right), `SE`, `S` (down), `SW`, `W` (right to left), `NW`.
- A word's **start** is the cell of its first letter and its **end** the cell of its last letter. The direction goes from the start to the end. A word written backwards starts at the right or bottom and runs `W` or `N`. Never swap its ends to make it read left to right.
- Letters must match exactly.

## When a word appears more than once

A word can fit in more than one place: written twice, hidden inside a longer word, or a palindrome that reads the same both ways. Give exactly one place, chosen this way:

1. Go through the cells row by row from the top, each row left to right, and take the **first cell** from which the word can be read.
2. From that cell, try the directions in the order `N`, `NE`, `E`, `SE`, `S`, `SW`, `W`, `NW` and take the **first** that spells the word.

So a palindrome is given from its earlier end, and a word that fits both up and across from the same cell is given as `N`.

## Output format

Explain briefly, then end the reply with `<answer>`, one line per bank word in the word bank's order, and `</answer>`, each on a line of its own. A found word is `WORD: row R col C to row R col C, DIR`, start first. A word that is not in the grid is `WORD: not found`. For example:

```
<answer>
WHALE: row 2 col 1 to row 2 col 5, E
CRAB: row 6 col 9 to row 3 col 9, N
STARFISH: not found
</answer>
```
