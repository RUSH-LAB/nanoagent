---
name: replay-minesweeper
description: Replay a Minesweeper click order on a known 5x5 board and report which clicks really revealed something, whether the game was won or lost, and how many safe cells ended up open.
---

# Replaying a Minesweeper click order

You get a 5 by 5 board with its mines, the first click, and a click order that lists every cell left covered after the first click, as a Minesweeper bot plans its game. Play the order on the board and report what happened.

## The board

- Rows and columns are numbered 0 to 4 from the top left. A cell's index is `row × 5 + column`, so indices run 0 to 24; convert cells given as row and column.
- A cell's clue is the number of mines among its up to eight neighbours (sideways and diagonal).
- Revealing a safe cell opens it. If its clue is 0, every neighbouring cell (diagonals included) that is not open opens too, and this flood repeats from each newly opened cell whose clue is 0.
- The game is won when every safe cell is open.

## Playing the order

1. Reveal the first click. It is not one of the reveals you report.
2. Go through the order in sequence. Pass over a cell that is already open (a flood opened it): it is not a reveal. Otherwise reveal it: that is a reveal.
3. Revealing a mine ends the game as lost; the mine is the last reveal.
4. If every safe cell is open after a reveal, the game ends as won.
5. Once the game has ended, the rest of the order is not played.

## Output format

Explain briefly, then end your reply with `<answer>` on a line of its own, these three lines, and `</answer>` on a line of its own:

```
Reveals: <the reveals as cell indices in the order played, separated by ", ">
Result: <won or lost>
Safe cells open: <how many safe cells are open at the end, those the first click opened included>
```
