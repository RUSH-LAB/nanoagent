---
name: best-move
description: Find the move that checkmates at once in a chess position, given in words, as a FEN or as a board picture, and name it in UCI.
---

# Mate in one

The position comes as each side's pieces described in words, as a FEN, or as a picture of the board (white at the bottom unless the coordinates say otherwise), with the side to move. The side to move has exactly one move that checkmates immediately.

## Steps

1. Set up the board exactly as given, with the side to move the person names. Neither side may castle or capture en passant, whatever a FEN says.
2. Go through every legal move of the side to move: a move is legal only if it leaves its own king out of check.
3. Keep the move after which the opponent is in check and has no legal move. That is checkmate. A check the opponent can escape (by moving the king, capturing the checker or blocking) is not mate, and stalemate (no legal move but not in check) is not mate either.
4. A pawn reaching the last rank must promote, and promoting to a queen is not always the mate: check each promotion piece (queen, rook, bishop, knight) on its own. Only the piece that mates is the answer.

Work it out exactly, square by square (a short script with the `chess` package, which is installed, is fine), never by feel.

## Output format

Say the move in words as you like, then end the reply with `<answer>`, then one line `Move: <move>`, then `</answer>`, each on a line of its own. The move is in UCI, lower case: the from square and the to square, plus the promotion piece's letter (`q`, `r`, `b` or `n`) for a promotion:

```
<answer>
Move: e7e8q
</answer>
```
