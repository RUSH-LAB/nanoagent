---
name: best-move
description: Finds the single checkmating move in a chess position, given the pieces and the side to move. Use when asked for the mate-in-one from a board position.
---

# Best move

## Task

You are given a chess position and must find the one legal move that delivers checkmate immediately. The side to move has exactly one such move.

## Input

The input consists of a board number, the side whose turn it is (white or black), possibly a FEN, and a list of pieces for each side. Each piece is a letter (K for king, Q for queen, R for rook, B for bishop, N for knight, P for pawn) followed by its square in algebraic notation (a file letter and a rank number). The pieces are grouped by color.

## Finding the move

1. Build the board from the given piece lists.
2. Assume that no castling or en passant is available.
3. Consider every legal move the side to move can make.
4. For each candidate move, check whether it leaves the opponent in checkmate.
5. The first move that satisfies this is the answer. Do not second-guess or look for alternatives; the puzzle guarantees uniqueness.

You may use any computational tools you have to help determine the move, but you must produce the correct UCI notation.

## Output

Your response must contain the board's number (as given), the side to move (as given), and the move in UCI notation: the from-square followed by the to-square, all lowercase (e.g., e2e4); a pawn promotion adds the lowercase letter of the new piece (e.g., e7e8q). No extra explanation is needed.

## Notes

- UCI notation uses the file letter (a-h) and rank number (1-8) for each square.
- The move must be legal and deliver checkmate.
- There is exactly one such move.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "board": <a whole number: the board's number, as given>,
  "to_move": "<one of white, black>",
  "move": "<the move in UCI>"
}
```

Its fields:

- `board` (whole number): The board's number, as given
- `to_move` (one of `white`, `black`): Whose turn it is, as given
- `move` (text): The move in UCI
