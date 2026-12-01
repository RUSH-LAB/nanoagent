---
name: forced-mate
description: Decides whether the side to move in a chess position can force checkmate within a number of its own moves, with an exhaustive proof tree and an audited mating line.
---

# Forced mate

## Task

You are given a complete six-field chess position in FEN and a limit on the attacker's moves (1, 2 or 3). The side to move is the attacker; the other side is the defender. Decide, under standard chess rules, whether the attacker can force checkmate within that many of its own moves, and write a complete proof tree, one illustrative mating line and an audit of that line. Work it out with your own code (a shell or Python is fine); no outside data is needed.

## Chess rules

- Use every legal move: captures, checks, pins, castling, en passant, and promotion to queen, rook, bishop or knight. A move is legal when it does not leave the mover's own king in check. Kings are never captured.
- Repetition and move-count draws do not exist here.
- Insufficient material: a position with no pawn, rook or queen on the board, where the pieces other than the kings are at most one piece, or are all bishops standing on squares of one color.

## Moves and positions

- Write moves in UCI coordinates: from-square then to-square, such as `e2e4`; castling is the king's move, such as `e1g1`; a promotion adds `q`, `r`, `b` or `n`, such as `a7a8q`.
- Write each position as a full six-field FEN. After a move: the side to move flips; a castling right is lost when that side's king moves, or when a move starts or ends on that rook's corner square; the en-passant field is the square a pawn skipped whenever it just moved two squares (whether or not a capture is possible), otherwise `-`; the halfmove clock resets to 0 after a pawn move or a capture, otherwise adds 1; the fullmove number adds 1 after Black moves.
- A position is in check when the side to move's king is attacked. It is checkmate when it is in check and the side to move has no legal move.

## The proof tree

The proof is a list of nodes, each `{"winning": ..., "reason": ..., "children": [...]}`. Node 0 is the given position, with a budget of 2 × limit − 1 plies; each child has one ply less than its parent.

Classify each node by these checks, in this order:

1. The side to move has no legal move: `reason` is `checkmate` if it is in check, else `stalemate`. `winning` is true only for a checkmate of the defender. `children` is `[]`.
2. Insufficient material: `reason` `insufficient_material`, `winning` false, `children` `[]`.
3. No plies left: `reason` `horizon`, `winning` false, `children` `[]`.
4. Otherwise `reason` is `branch`, and `winning` says whether the attacker forces mate from here within the remaining plies.

A branch's `children` are `{"move": <UCI move>, "child": <index of the node after that move>}`:

- When `winning` is true at an attacker node, or false at a defender node, list exactly one move: one that keeps that outcome.
- When `winning` is true at a defender node, or false at an attacker node, list every legal move, each in its own child.
- Every child has the same `winning` value as its parent.

Every child index is greater than its parent's index, every node other than node 0 is the child of exactly one edge, and there are no other nodes. At most 4096 nodes.

## Status, first move and line

- `status` is `forced_mate` when node 0 is winning, otherwise `no_forced_mate_within_bound`.
- With a forced mate, the line starts at node 0 and follows the first child of each node until a node with no children. `first_move` is that line's first move. Each line entry gives the move, the FEN after it, whether that position is in check and whether it is checkmate. The last entry must be checkmate.
- With no forced mate, `first_move` is null, `line` is `[]` and `line_audit` is null.

## Line audit

Audit the line's moves from the given FEN: `request` holds the given FEN and the line's moves. Replay them: `steps` repeats an entry for each legal move (same form as the line), stopping before the first illegal one; `legal` says whether all were legal and `first_illegal_index` is the zero-based index of the first illegal move, or null. `final_fen` is the position after the legal moves. `ends_in_checkmate` is true when every move is legal and that final position is checkmate. `winner` is `white` or `black`, the side that gave that checkmate, or null. `is_mating_line` is true when the line is nonempty, all legal, and ends in checkmate given by the attacker.

## Display answer and algebraic notation

Write each move of the line in standard algebraic notation (SAN): the piece letter K, Q, R, B or N (none for a pawn); if another piece of the same kind could also legally move to that square, add the from-file when it differs from all such pieces, else the from-rank when it differs from all of them, else both; a pawn capture starts with the pawn's from-file; `x` for a capture (en passant included); the to-square; `=` and the promoted piece letter for a promotion; then `#` when the move gives checkmate, or `+` when it gives check. Castling is `O-O` or `O-O-O`.

`answer` is exactly one of these, where `<Side>` is `White` or `Black`, the attacker:

- With a forced mate: `<Side> can force checkmate within <limit> move(s). Play <SAN of the first move> (<UCI of the first move>). Example: <SAN of every move in the line, separated by single spaces>. The line audit confirms every move is legal and the final move is checkmate. The strategy certificate covers every legal defense. Puzzle rules exclude repetition and move-count draws.`
- Without: `<Side> has no forced mate within <limit> move(s). Longer wins may still exist. Puzzle rules exclude repetition and move-count draws.`

`request` repeats the given FEN exactly and the limit as `max_moves`.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value.

```json
{
  "answer": "<ready-to-display answer, including checked SAN, independently verified with the result>",
  "request": {
    "fen": "<the given FEN, exactly>",
    "max_moves": "<a whole number, not text: 1, 2, or 3 attacker moves>"
  },
  "status": "<one of forced_mate, no_forced_mate_within_bound>",
  "first_move": "<first certified winning UCI move, or null when no mate within the bound, or null>",
  "line": [
    {
      "move": "<legal UCI coordinate move, e.g. e2e4, e1g1, a7a8n; never null moves>",
      "fen": "<complete resulting FEN, with en-passant field in strict FEN form>",
      "in_check": "<true or false, not text: boolean>",
      "checkmate": "<true or false, not text: boolean>"
    }
  ],
  "line_audit": {
    "request": {
      "fen": "<complete six-field standard-chess starting FEN; historical rights must be stated>",
      "moves": [
        "<string>"
      ]
    },
    "legal": "<true or false, not text: true only if every supplied move is legal from its preceding position>",
    "first_illegal_index": "<a whole number, not text: zero-based index of first illegal move; null if all are legal, or null>",
    "steps": [
      {
        "move": "<legal UCI coordinate move, e.g. e2e4, e1g1, a7a8n; never null moves>",
        "fen": "<complete resulting FEN, with en-passant field in strict FEN form>",
        "in_check": "<true or false, not text: boolean>",
        "checkmate": "<true or false, not text: boolean>"
      }
    ],
    "final_fen": "<position after the legal prefix; starting FEN if prefix empty>",
    "ends_in_checkmate": "<true or false, not text: true only when the entire supplied line is legal and its final position is mate>",
    "winner": "<one of white, black, or null>",
    "is_mating_line": "<true or false, not text: true only for a nonempty legal line ending in checkmate by the original side to move. A mating line alone does not prove the opponent cannot defend differently>"
  },
  "proof": [
    {
      "winning": "<true or false, not text: whether the original side to move forces mate within the remaining ply bound>",
      "reason": "<one of branch, checkmate, stalemate, insufficient_material, horizon>",
      "children": [
        {
          "move": "<string>",
          "child": "<a whole number, not text: index of a later proof node; each non-root node has exactly one parent>"
        }
      ]
    }
  ]
}
```

Its fields:

- `answer` (text): Ready-to-display answer, including checked SAN, independently verified with the result
- `request` (object)
  - `fen` (text): The given FEN, exactly
  - `max_moves` (whole number): 1, 2, or 3 attacker moves
- `status` (one of `forced_mate`, `no_forced_mate_within_bound`)
- `first_move` (text or null): First certified winning UCI move, or null when no mate within the bound
- `line` (list): One illustrative legal mate line; [] for no forced mate
  - `move` (text): Legal UCI coordinate move, e.g. e2e4, e1g1, a7a8n; never null moves
  - `fen` (text): Complete resulting FEN, with en-passant field in strict FEN form
  - `in_check` (true or false)
  - `checkmate` (true or false)
- `line_audit` (object or null): The audit of the line's moves from the given FEN; null for no forced mate
  - `request` (object)
    - `fen` (text): Complete six-field standard-chess starting FEN; historical rights must be stated
    - `moves` (list): 0 to 12 UCI coordinate moves in order, with q/r/b/n suffix for promotion
  - `legal` (true or false): True only if every supplied move is legal from its preceding position
  - `first_illegal_index` (whole number or null): Zero-based index of first illegal move; null if all are legal
  - `steps` (list): The legal prefix, stopping before the first illegal move
    - `move` (text): Legal UCI coordinate move, e.g. e2e4, e1g1, a7a8n; never null moves
    - `fen` (text): Complete resulting FEN, with en-passant field in strict FEN form
    - `in_check` (true or false)
    - `checkmate` (true or false)
  - `final_fen` (text): Position after the legal prefix; starting FEN if prefix empty
  - `ends_in_checkmate` (true or false): True only when the entire supplied line is legal and its final position is mate
  - `winner` (one of `white`, `black` or null)
  - `is_mating_line` (true or false): True only for a nonempty legal line ending in checkmate by the original side to move. A mating line alone does not prove the opponent cannot defend differently
- `proof` (list): Complete-defense or escape certificate; root 0, at most 4096 nodes
  - `winning` (true or false): Whether the original side to move forces mate within the remaining ply bound
  - `reason` (one of `branch`, `checkmate`, `stalemate`, `insufficient_material`, `horizon`)
  - `children` (list): One edge or every legal move, as described above
    - `move` (text)
    - `child` (whole number): Index of a later proof node; each non-root node has exactly one parent
