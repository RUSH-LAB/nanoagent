---
name: number-grid
description: Numbers a crossword grid's across and down entries using the standard row-wise rule and saves the numbers to the required JSON file. Use it when a crossword puzzle needs numbering.
---

# Number grid

## Goal
Number a crossword grid's across and down entries by the standard rule, then save the assigned numbers to the required file.

## Provided data
The case gives you the list of runs in the grid. Each run has a starting cell, a direction, and a length. The runs are in reading order: row by row from top to bottom, left to right. When a cell starts both an across and a down run, the across run is listed before the down run for that cell. Single-cell runs are included.

## Numbering rule
- Keep a counter, starting at 0.
- Process the runs in the order given.
- For each run:
  - If its length is 1, assign 0.
  - Else if the run immediately before it in the list starts at the same cell and has a positive number, assign that same number.
  - Else increase the counter by 1 and assign the new counter value.
- This matches the standard crossword numbering convention: read cells row by row, left to right, and give the next number to each cell that starts at least one entry (an across or down run of 2 or more white cells). A cell that starts both directions uses the one number for both.
- The rule has no exceptions. Apply it mechanically.

## Working out the numbers
You can compute the assignments by hand or with a script; use a shell or Python if you like. Work from the provided run list. If the runs are supplied in separate groups, process them in the order given and continue the same counter across groups. Do not reorder, sort, or change the runs.

## File to write
Alongside the answer file, write a JSON file at `crossword/<puzzle-name>.json`, where `<puzzle-name>` is the puzzle identifier given in the case. Create the `crossword` directory if it does not exist.

The JSON object has exactly one key, `numbers`, whose value is the list of assigned numbers, the same list as in `answer.json`. Add no other keys.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "numbers": [
    <a whole number: integer>
  ]
}
```

Its fields:

- `numbers` (list): one whole number per run, in the order the runs are given
