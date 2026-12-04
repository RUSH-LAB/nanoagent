---
name: forced-mate
description: Find how fast the side to move in a chess position can force checkmate, up to 3 of its moves, and a first move that does it.
---

# Forced mate

Someone gives you a chess position, says whose move it is and asks whether that side can force checkmate within some number of its own moves. Find the fewest moves in which it can, and a first move that does it.

The `chess` package (python-chess) is installed in your Python; write a small search with it rather than solving the position by eye.

## The position

- Set up exactly the pieces the person names, on the squares they name, with the side to move they name.
- **Castling** is allowed only when the person says that king and that rook have not moved yet. If they don't say so, there are no castling rights, even when the king and rook stand on their starting squares.
- **En passant** is allowed only when the person says the opponent's last move was a pawn advancing two squares; then that pawn may be captured en passant on the next move only.

## Rules

1. The side to move is the attacker, whether it is White or Black; the other side is the defender.
2. **Mate in N** means the attacker can checkmate on its Nth move or earlier against every possible defense, not just along one line where the defender cooperates. Moves alternate: attacker, defender, attacker, and so on.
3. Every legal move counts, for both sides: captures, quiet moves, castling and en passant where allowed, and promotion to a queen, rook, bishop or knight.
4. Checkmate is check with no legal move. **Stalemate is not a win**: a line that ends in stalemate fails. A position with too little material to mate (bare kings, king and one minor piece against king, or only bishops all on squares of one color) ends the game without a win.
5. Repetition and the fifty-move rule do not apply.
6. **Search as far as the person asks**, counting the attacker's moves: 1, 2 or 3. If they don't say, search up to 3; never search beyond 3. Report the **fewest** moves that force mate, even when they asked about more: if they ask for mate in three and there is a mate in one, the answer is mate in 1.
7. The first move must force mate in that fewest number of moves. If several first moves do, give any one of them.

## The reply

Write moves in coordinates: the from-square then the to-square, in lowercase, such as `e2e4`; a promotion adds the new piece's lowercase letter, such as `a7a8n`; castling is the king's move, such as `e1g1`.

End the reply with the answer between `<answer>` and `</answer>`, on lines of their own. With a forced mate, the lines inside are `Mate in: ` and the fewest number of attacker moves, then `First move: ` and the move:

```
<answer>
Mate in: 2
First move: d1h5
</answer>
```

With no forced mate within the moves searched, the one line inside is `Mate in: none`:

```
<answer>
Mate in: none
</answer>
```
