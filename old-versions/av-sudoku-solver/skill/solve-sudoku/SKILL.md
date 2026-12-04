---
name: solve-sudoku
description: Solves a 9x9 Sudoku puzzle or determines that no valid solution exists. Use it whenever a Sudoku grid is provided and the completed rows are requested.
---

# Solve sudoku

## Goal

Take the 9x9 Sudoku grid from the message and fill every empty cell so that the completed grid satisfies all Sudoku rules. If no such completion exists, report that the puzzle has no valid solution.

## Grid and conventions

- The grid has nine rows and nine columns, read top row to bottom row and left to right within each row.
- A cell is either a given digit or an empty cell, shown by a dot/blank marker.
- A given digit is already fixed and must remain exactly as provided.
- The nine 3x3 boxes are the standard blocks formed by the first, middle, and last three rows and by the first, middle, and last three columns.
- No units, rounding, or tie-breaking apply; the only values are the digit labels 1–9.
- If more than one valid completion exists, any one valid completion is acceptable.

## Sudoku rules

- Fill every empty cell with a digit 1–9.
- Every row must contain each digit 1–9 exactly once.
- Every column must contain each digit 1–9 exactly once.
- Every 3x3 box must contain each digit 1–9 exactly once.
- A valid completed grid keeps all given digits and has no repeated digit in any row, column, or 3x3 box.

## Method

- Work from the grid given in the message. You may use any tools you have, including a shell or Python, to reason, search, or verify.
- You may fill cells by logical deduction, write a solver, or do both.
- If you find a complete valid grid, use it as your answer.
- If you prove that no complete valid grid can satisfy the rules, report that the puzzle is unsolvable.
- If you cannot find a complete grid and cannot prove unsolvability, report that you could not solve it, and include your best partial attempt if you have one.

## Reporting

- State whether the puzzle has any valid completion.
- If it has one, report the completed grid as nine rows of nine digits, preserving the positions of all given digits and the original row order.
- If it has none, do not present an invented completed grid.
- If you gave up, say so and do not present an unverified grid as verified.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "solvable": <true or false: whether the puzzle has any solution at all>,
  "solution": [
    "<string>"
  ],
  "gave_up": <true or false: true only if you could not solve it>
}
```

Its fields:

- `solvable` (true or false): Whether the puzzle has any solution at all
- `solution` (list): The solved grid as nine rows of nine digits 1 to 9, keeping every given; empty if unsolvable
- `gave_up` (true or false): True only if you could not solve it
