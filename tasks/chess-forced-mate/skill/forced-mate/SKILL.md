---
name: forced-mate
description: Find how fast the side to move in a chess position can force checkmate, up to 4 of its moves, and every first move that does it.
---

# Forced mate

Someone gives you a chess position, says whose move it is and asks whether that side can force checkmate within some number of its own moves. Find the fewest moves in which it can, and every first move that forces mate in that many.

Don't solve it by eye: ask the engine. Stockfish 11 is installed as the command `stockfish` (a UCI engine, next to your `python`), and the `chess` package (python-chess) can drive it with `chess.engine.SimpleEngine.popen_uci("stockfish")`.

## The position

- Set up exactly the pieces the person names, on the squares they name, with the side to move they name.
- **Castling** is allowed only when the person says that king and that rook have not moved yet. If they don't say so, there are no castling rights, even when the king and rook stand on their starting squares.
- **En passant** is allowed only when the person says the opponent's last move was a pawn advancing two squares; then that pawn may be captured en passant on the next move only.

## Rules

1. The side to move is the attacker, whether it is White or Black; the other side is the defender.
2. **Mate in N** means the attacker can checkmate on its Nth move or earlier against every possible defense, not just along one line where the defender cooperates. Moves alternate: attacker, defender, attacker, and so on.
3. Every legal move counts, for both sides: captures, quiet moves, castling and en passant where allowed, and promotion to a queen, rook, bishop or knight.
4. Checkmate is check with no legal move. **Stalemate is not a win**, and neither is a position with too little material to mate.
5. **Ask the engine about every legal first move, one at a time.** Configure Stockfish with `Threads` 1 and `Hash` 16, and for each legal first move of the attacker start a new game (`ucinewgame`) and search that move alone (`searchmoves` it; in python-chess, `root_moves=[move]`) to depth 18. A score of mate in k, with k above 0, means that first move forces mate in k attacker moves, counting the first move itself. Any other score means it forces no mate the engine found.
6. **Search as far as the person asks**, counting the attacker's moves: 1, 2, 3 or 4. If they don't say, the limit is 4; never go beyond 4. Never go beyond what they ask either: if they ask for mate in two and the fastest mate takes three moves, there is no forced mate within the moves searched. Report the **fewest** moves that force mate, even when they asked about more: if they ask for mate in three and there is a mate in one, the answer is mate in 1.
7. **Every first move**: list every first move whose mate distance is that fewest number, not just the engine's favourite. A move that forces mate only in more moves is not listed.

## Output format

Write moves in coordinates: the from-square then the to-square, in lowercase, such as `e2e4`; a promotion adds the new piece's lowercase letter, such as `a7a8n`; castling is the king's move, such as `e1g1`.

End the reply with the answer between `<answer>` and `</answer>`, on lines of their own. With a forced mate, the lines inside are `Mate in: ` and the fewest number of attacker moves, then `First moves: ` and every first move that forces it, in alphabetical order, separated by a comma and a space:

```
<answer>
Mate in: 2
First moves: d1h5, f3f7
</answer>
```

With no forced mate within the moves searched, the one line inside is `Mate in: none`:

```
<answer>
Mate in: none
</answer>
```
