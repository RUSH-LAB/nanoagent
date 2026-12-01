---
name: best-move
description: Finds the best next move on a tic-tac-toe board image, including 3x3 and 4x4 games. Use when asked what to play.
---

# Best move

## Job
Given a tic-tac-toe position as rows of text, find the best move for the player whose turn it is. The position is legal, unfinished, and has no winner. The grid is 3x3 if there are three rows, and 4x4 if there are four rows.

## Board layout
Rows are given from top to bottom. Empty cells are dots. Columns are labelled with letters from the left; rows are numbered from the bottom. A cell is named by one column letter plus one row number. On a 3x3 board, columns are a through c and rows are 1 through 3. On a 4x4 board, columns are a through d and rows are 1 through 4.

## Whose turn
Count the marks. X moves first, so the player to move is X when both have the same number of marks; otherwise it is O.

## Winning lines
On a 3x3 board, three marks in a row along any row, column, or diagonal wins. On a 4x4 board, four marks in a row along any whole row, column, or diagonal wins.

## Choosing the move
Use this priority:
1. Win now if the player to move can complete a winning line.
2. Otherwise, if the opponent has exactly one immediate winning line, play in its empty cell to block it.
3. Otherwise, if possible, play a move that creates two threats at once: two lines that each need only one more mark to win.
4. Otherwise, play a move that keeps the draw. If no move keeps the draw, any legal move is acceptable.

A threat is a line that a player could complete on their next move. If more than one move meets the highest applicable priority, any of those moves is acceptable. You may use your own tools to work out the move.

## Reporting
Think briefly, then report all three required pieces: the board's number exactly as given, the player to move, and the chosen cell.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "board": <a whole number: the board's number, as given>,
  "player": "<one of X, O>",
  "move": "<the cell to mark>"
}
```

Its fields:

- `board` (whole number): The board's number, as given
- `player` (one of `X`, `O`): The player to move
- `move` (text): The cell to mark
