---
name: game-review
description: Find the best move at a moment of a chess game the person has as a PGN file, as Stockfish sees it, for reviewing a played game.
---

# Best move in a played game

Someone is going over one of their chess games, which they have as a PGN file (the export a chess site or app gives, or a game typed in after an over-the-board game), and asks what the best move was at some moment. The best move is the engine's: don't judge it by eye.

## Find the game

- A PGN file can hold several games. Take the one the person describes: by opponent, round, result, date or event, as the headers say.
- Work out which side the person played, from what they say or their name in the `White` and `Black` headers.
- Use only the game's main line. Comments in braces, clock times, side lines in parentheses (a coach's or an engine's suggestions) and annotation marks are not moves of the game.
- The game starts from the usual starting position, unless its headers hold a `FEN` (with `SetUp "1"`), the position it starts from.

## Find the moment

- **Move N** of a side is that side's Nth move, the moves being numbered as in the PGN. For White it is the position before White's Nth move; **for Black it is the position after White's Nth move**, before Black's Nth. A person who says "my 30th move" as Black means the position after `30.` White's move.
- When the person names the move they played ("I played Rg1 there"), it is the position just before that move; check that the move is the one the game has there.
- The best move is for the side to move in that position.

## Ask the engine

Stockfish 11 is installed as the command `stockfish` (a UCI engine, next to your `python`), and the `chess` package (python-chess) reads PGN files (`chess.pgn.read_game`) and drives the engine (`chess.engine.SimpleEngine.popen_uci("stockfish")`).

Configure Stockfish with `Threads` 1 and `Hash` 16, start a new game (`ucinewgame`), give it the position (the game's moves from its start, or that position's FEN) and search to depth 20 (`go depth 20`). Its best move (`bestmove`, the first move of its main line) is the answer, whatever the person played or thinks.

## Output format

Write the move in standard algebraic notation (SAN), exactly as python-chess's `board.san(move)` writes it in that position: the piece letter (none for a pawn), the from-file or from-rank only when needed to tell two pieces apart, `x` for a capture, the destination square, `=` and the piece letter for a promotion, then `+` for check or `#` for checkmate; castling is `O-O` or `O-O-O`.

End the reply with the answer between `<answer>` and `</answer>`, each on a line of its own, holding one line: `Move: ` and the best move:

```
<answer>
Move: Nxe5+
</answer>
```
