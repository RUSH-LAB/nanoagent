---
name: best-move
description: Find the move that checkmates at once in a chess position given as a FEN or as each side's pieces, and name it in UCI.
---

# Mate in one

The position comes as a FEN or as each side's pieces by square (K Q R B N P: king, queen, rook, bishop, knight, pawn, e.g. `Kg1, Pe4`), with the side to move. The side to move has exactly one move that checkmates immediately.

## Steps

1. Set up the board exactly as given. Neither side may castle or capture en passant, whatever a FEN says.
2. Go through every legal move of the side to move: a move is legal only if it leaves its own king out of check.
3. Keep the move after which the opponent is in check and has no legal move. That is checkmate; stalemate (no legal move but not in check) is not.
4. A pawn reaching the last rank must promote, and promoting to a queen is not always the mate: check each promotion piece (queen, rook, bishop, knight) on its own. Only the piece that mates is the answer.

Work it out exactly, square by square (a short script with a chess library or your own move generator is fine), never by feel.

## The reply

End the reply with one line giving the move in UCI, lower case: the from square and the to square, plus the promotion piece's letter (`q`, `r`, `b` or `n`) for a promotion:

```
Move: e7e8q
```
