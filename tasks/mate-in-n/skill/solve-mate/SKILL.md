---
name: solve-mate
description: Find every key move of a chess mate-in-one or mate-in-two problem given as a FEN, by searching the legal game tree.
---

# Solving a mate-in-n problem

The person gives a position as FEN (the side to move is in its second field) and says mate in 1 or mate in 2. Find every key: every first move of the side to move that forces checkmate within n of its own moves, whatever the other side replies. Search it with code (a chess library or your own move generator) from the given position; do not trust the eye.

## Rules

- Moves are legal chess moves in the FEN's position, including castling and en passant where the FEN allows them, and promotion to queen, rook, bishop or knight; each promotion piece is a different move.
- **Mate in 1**: a key is a move that checkmates.
- **Mate in 2**: a key is a move that checkmates at once, or after which the other side has legal replies and every one of them allows a checkmating move.
- **Stalemate is not mate.** A move that leaves the other side with no legal move and not in check is a draw, not a key, and a reply line ending in stalemate refutes the key.
- Try every legal first move, quiet ones included: in composed problems the key is often a quiet move, and a problem can have more than one key (a cook). Report them all.

## Output format

Write moves in coordinates: the from-square then the to-square, in lowercase, such as `e2e4`; a promotion adds the new piece's lowercase letter, such as `g7g8n`; castling is the king's move, such as `e1g1`.

Explain the main line briefly, then end the reply with the answer between `<answer>` and `</answer>`, each on a line of its own, holding one line: `Keys:` and every key in alphabetical order, separated by `, `, or `none` if no first move forces mate within n.

```
<answer>
Keys: d2f3, e1a1
</answer>
```
