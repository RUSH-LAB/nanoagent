---
name: solve-word-search
description: Finds target words in a letter grid, reporting canonical positions and direction for each, or not found. Use it when asked to solve word-search puzzles with exact case-sensitive matches.
---

# Solve word search

## Job
You are given a rectangular character grid and a list of target words. For each target word, find one contiguous straight-line occurrence in the grid. Matching is exact and case-sensitive.

## Grid and directions
- The grid is made of character rows, all the same length.
- Coordinates are one-based: row 1 is the top row, column 1 is the leftmost column.
- A valid occurrence is a straight run of letters, with no gaps or turns, entirely inside the grid, in one of these directions: N, NE, E, SE, S, SW, W, NW.
- The direction is measured from the target word's first letter to its final letter.

## Canonical choice
If the same target word appears more than once, choose the occurrence used for the result as follows:
1. Scan possible starting cells in row-major order: top row from left to right, then the next row, and so on.
2. At each starting cell, test directions in exactly this order: N, NE, E, SE, S, SW, W, NW.
3. Stop at the first starting cell and first direction that spells the word. Therefore a one-letter word is reported with direction N.

## Reporting
For each target word, in the same order the target words were given, report:
- whether it was found;
- if found, the starting coordinates, ending coordinates, and the direction from first to final letter;
- if not found, all coordinates and the direction are null.

Work out the answer yourself from the data in the message. You may use a shell or Python as you like; no special tools or files are provided.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "solutions": [
    {
      "word": "<one target word from the input list>",
      "found": <true or false: whether the target word occurs in the grid>,
      "start_row": <a whole number or null: one-based row of the first letter, or null when not found>,
      "start_column": <a whole number or null: one-based column of the first letter, or null when not found>,
      "end_row": <a whole number or null: one-based row of the final letter, or null when not found>,
      "end_column": <a whole number or null: one-based column of the final letter, or null when not found>,
      "direction": "<one of N, NE, E, SE, S, SW, W, NW, or null when not found>"
    }
  ]
}
```

Its fields:

- `solutions` (list): Exactly one solution for every target word in input order
  - `word` (text): One target word from the input list
  - `found` (true or false): Whether the target word occurs in the grid
  - `start_row` (whole number or null): One-based row of the first letter, or null when not found
  - `start_column` (whole number or null): One-based column of the first letter, or null when not found
  - `end_row` (whole number or null): One-based row of the final letter, or null when not found
  - `end_column` (whole number or null): One-based column of the final letter, or null when not found
  - `direction` (one of `N`, `NE`, `E`, `SE`, `S`, `SW`, `W`, `NW` or null): Direction from the first letter to the final letter, or null when not found
