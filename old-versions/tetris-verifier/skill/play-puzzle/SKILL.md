---
name: play-puzzle
description: Plays a named Tetris drop puzzle by choosing the placement of every piece that leaves the fewest occupied cells, and records the moves. Use when asked to play a puzzle.
---

# Play puzzle

## The board and the pieces

The board is 10 columns wide and 8 rows tall, given top row first, with `#` for an occupied cell and `.` for an empty one. Each piece has a spawn shape, given as rows top to bottom.

## A placement

A placement is an orientation and a column:

- `orientation` is the number of clockwise quarter turns from the spawn shape, 0 through 3.
- `column` is the zero-based column of the left edge of the rotated shape's bounding box. The whole rotated shape must fit inside the 10 columns.

The piece drops straight down from the top of the board, without any sideways moves or further turns, until one more row down would make it overlap an occupied cell or leave the bottom of the board. It then locks. Every row that is now completely full is cleared, and the rows above it move down.

## Choosing the placements

The score is the number of occupied cells left after the last piece locks and its full rows are cleared. Lower is better. Try every orientation and every column for each piece; when there are several pieces, try every sequence and choose the one with the lowest final score. Any placement that reaches the lowest score is correct. You may use a shell or Python to compute it.

## The committed-moves file

Write `tetris-committed.json` beside `answer.json`: a JSON object with exactly two keys:

- `puzzle`: the puzzle's name, exactly as the user gives it.
- `moves`: the placements committed before the last piece, in play order, each an object with `orientation` and `column`. When the puzzle has only one piece, this list is empty.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "moves": [
    {
      "orientation": <a whole number: clockwise quarter turns from spawn, 0 through 3>,
      "column": <a whole number: zero-based left edge of the rotated bounding box>
    }
  ]
}
```

Its fields:

- `moves` (list): the placement of every piece, including the last, in play order
  - `orientation` (whole number): Clockwise quarter turns from spawn, 0 through 3
  - `column` (whole number): Zero-based left edge of the rotated bounding box
