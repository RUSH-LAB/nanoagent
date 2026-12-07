---
name: solve-sudoku
description: Solve a 9x9 sudoku from a screenshot or photo of it, or tell the person it has no solution.
---

# Solve a sudoku

A sudoku is a 9x9 grid of cells in nine 3x3 boxes. Some cells hold the puzzle's given digits; the solution fills every other cell with a digit 1 to 9 so that every row, every column and every 3x3 box holds each digit 1 to 9 exactly once, keeping every given digit where it is.

## Read the puzzle

The puzzle is only its givens. In a sudoku app's screenshot the givens are the digits in the app's plain colour (usually black). These are not givens, and you leave them out:

- the player's own entries, written in another colour (usually blue): they may be wrong;
- notes, the small digits in a cell's corners.

Read the givens carefully, row by row; one digit misread is a different puzzle.

## Solve it

Solve the puzzle from its givens alone, as shown, never as you think it should have been. If the givens have no solution, the answer is that there is none, even if you suspect a digit was copied wrong or the player made a mistake; say what you suspect outside the answer. You may solve it any way you like, by reasoning or with a program, but check that the solution keeps every given and repeats no digit in any row, column or box.

## Output format

End your reply with `<answer>` on a line of its own, then the solved grid as nine lines of nine digits each, the top row first, with no spaces (for example `534678912`), then `</answer>` on a line of its own. If the puzzle has no solution, put the single line `No solution` between `<answer>` and `</answer>` instead.
