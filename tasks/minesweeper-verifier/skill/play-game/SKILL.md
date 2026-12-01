---
name: play-game
description: Plays a fixed Minesweeper round as the opponent from a given reveal order and reports the game's identifier, reveal history and outcome.
---

# Play game

You play one round of Minesweeper as the opponent. You are given the board's size and mine positions, the opening cell, a reveal order of cell indices, and a nonce. Replay the order on the board and report what happened.

## The board

- The board is 5 by 5. Rows and columns are numbered 0 to 4 from the top left. A cell's index is `row × 5 + column`, so indices run 0 to 24.
- A cell's clue is the number of mines among its up to eight neighbours (sideways and diagonal).
- Revealing a safe cell opens it. If its clue is 0, every neighbouring cell that is not a mine and not yet open is opened too, and this flood fill repeats from each newly opened cell whose clue is 0.
- The board has 25 cells and 4 mines, so the game is won when all 21 safe cells are open.

## Playing the order

1. Reveal the opening cell first. It is not part of the history.
2. Then go through the reveal order in sequence. Skip any index whose cell is already open. Otherwise reveal it and add it to the history.
3. If the revealed cell is a mine, the game ends with status `lost`; the mine is the last history entry.
4. If all 21 safe cells are open after a reveal, the game ends with status `won`.
5. Once the game ends, ignore the rest of the order.

## The game identifier

The identifier is `round-<nonce>-<codes>`: the nonce exactly as given, then one character per history entry, in order, encoding that cell's index with `0`-`9` for indices 0 to 9 and `a`-`o` for indices 10 to 24 (`a` is 10, `o` is 24).

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "game_id": "<the game identifier>",
  "history": [
    {
      "row": <a whole number: zero-based row, 0 to 4>,
      "col": <a whole number: zero-based column, 0 to 4>
    }
  ],
  "status": "<won or lost>"
}
```

Its fields:

- `game_id` (text): the game identifier
- `history` (list): every explicit reveal, in the order played, not including the opening
  - `row` (whole number): zero-based row, 0 to 4
  - `col` (whole number): zero-based column, 0 to 4
- `status` (text): `won` or `lost`
