---
name: play-game
description: Replay a Minesweeper reveal order on a known 5x5 board and report which cells were actually revealed, whether the game was won or lost, and how many safe cells ended up open.
---

# Replay a Minesweeper game

You are given a 5 by 5 board with its mines, the opening cell, and a reveal order. Play the order on the board and report what happened.

## The board

- Rows and columns are numbered 0 to 4 from the top left. A cell's index is `row × 5 + column`, so indices run 0 to 24. If cells are given as row and column, convert them.
- A cell's clue is the number of mines among its up to eight neighbours (sideways and diagonal).
- Revealing a safe cell opens it. If its clue is 0, every neighbouring cell that is not a mine and not yet open opens too, and this flood repeats from each newly opened cell whose clue is 0.
- The game is won when every safe cell is open (cells minus mines).

## Playing the order

1. Reveal the opening cell first. It does not count as one of the player's reveals.
2. The order must name every cell still covered after the opening exactly once; if it does not, say so and stop.
3. Go through the order in sequence. Skip any cell that is already open (a flood may have opened it). Otherwise reveal it: that is one of the player's reveals.
4. Revealing a mine ends the game as lost; the mine is the last reveal.
5. If every safe cell is open after a reveal, the game ends as won.
6. Once the game has ended, ignore the rest of the order.

## The reply

Explain briefly, then end with exactly these three lines:

```
Reveals: <the player's reveals as cell indices in the order played, separated by ", ">
Result: <won or lost>
Safe cells open: <number of safe cells open at the end, the opening's included>
```
