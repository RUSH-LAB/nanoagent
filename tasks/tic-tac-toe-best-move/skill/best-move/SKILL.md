---
name: best-move
description: Find the best next move in a tic-tac-toe game, 3 by 3 with three in a row or 4 by 4 with four in a row, by searching the whole game.
---

# Best tic-tac-toe move

The person describes a game in progress, on a 3 by 3 board where three in a row wins or a 4 by 4 board where four in
a row wins (along a whole row, column or diagonal), and asks for the best move for the player whose turn it is.

## Rules

- Build the board from the description and check it: X moves first and the players alternate, so X is to move when
  both have as many marks, otherwise O. Nobody has won yet.
- The best move is the one that forces the best result against any reply: a win, the sooner the better; failing that,
  a draw; failing that, a loss, the later the better. Rules of thumb (take the centre, block first, make two threats)
  are not enough: a block can lose to a second threat, and a corner can lose where only one square holds the draw.
- Find it by searching the whole game tree with code (minimax over every remaining move), not by eye.

## Cells

Name a cell by its column letter from the left (a, b, c, then d on a 4 by 4 board) and its row number from the
bottom (1 is the bottom row). On a 3 by 3 board the top left corner is a3 and the bottom right is c1.

## Output format

Explain briefly in words where to play, then end your reply with `<answer>` on a line of its own, `Move: ` and the
cell, then `</answer>` on a line of its own:

```
<answer>
Move: b2
</answer>
```
