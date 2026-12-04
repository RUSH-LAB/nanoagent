---
name: solve-mate
description: Finds the key move that forces checkmate in one or two moves, with a legal mating line. Use it when asked to solve a chess mate-in-one or mate-in-two puzzle.
---

# Solve mate

## Job

You are given a chess position and a mate count n (1 or 2). The side to move can force checkmate within n of its own moves, however the other side defends. Find the key move: the side to move's first move that forces this. Also produce one legal main line that starts with the key and ends in checkmate.

## Conventions

- The side to move is the attacker; the other side is the defender. The attacker may be White or Black.
- Write moves in UCI notation: from-square, to-square, and a promotion letter q, r, b or n when a pawn reaches the last rank. Do not use SAN.
- A check is a move that puts the defender in check; a capture is a move that takes a defender piece; a quiet move is neither.
- For n = 1, the key must itself be a checkmating move.
- For n = 2, after the key: if the defender is checkmated, the key is valid; if the defender is stalemated, the key is invalid; otherwise every legal defender reply must allow the attacker a legal checkmating move. A standard mate-in-2 key will not be an immediate mate.
- Stalemate is not checkmate.

## Search

Use your own tools (shell, Python, a chess library, or your own move generator) to enumerate legal moves and search the game tree. Work from the given starting position directly; do not rely on mental chess.

1. Parse the starting position and n from the input.
2. Generate all legal first moves for the attacker.
3. For n = 1, test each first move for checkmate. Any checkmating move is a correct key.
4. For n = 2:
   - For each candidate first move, determine whether the defender is checkmated, stalemated, or has legal replies.
   - Reject stalemate; accept immediate checkmate; otherwise the candidate works only if every legal defender reply has at least one attacker move that checkmates.
   - Test candidates in this order: checks first, then captures, then quiet moves; within each group, prefer moves that give the defender the fewest legal replies.
   - Stop at the first candidate that works.

## Main line

- For n = 1, the main line is just the key.
- For n = 2, if the key is not already checkmate, choose any legal defender reply and any attacker mating reply to that reply; the main line is key, defender reply, mating reply. If the key is already checkmate, the main line is just the key.
- Use actual UCI moves only; never use a wildcard. The main line must be legal and end in checkmate.
- Keep the input's identifier exactly as given when providing the answer.

Verify the key and the main line with your tools before writing the answer.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "puzzle_id": "<the puzzle's id, exactly as the task gives it>",
  "key_move": "<the side to move's first move, which must force mate within n whatever the other side plays; a move in UCI notation>",
  "main_line": [
    "<a move in UCI notation>"
  ]
}
```

Its fields:

- `puzzle_id` (text): The puzzle's id, exactly as the task gives it
- `key_move` (text): The side to move's first move, which must force mate within n whatever the other side plays; a move in UCI notation
- `main_line` (list): One line of play from the starting position, in UCI
