---
name: check-level-pieces
description: For a level of our block-puzzle game, find which of the offered pieces fill the board's gap exactly.
---

# Checking which pieces fill a level's gap

Our block-puzzle game shows a board with one gap and a tray of pieces. A level is solved by dropping in a piece that fills the gap exactly. Designers and testers ask which pieces do.

## The level file

```
// Level 7
BOARD
######
#...##
######
PIECE A
##
.#
PIECE B
###
#..
```

Lines starting with `//` are comments. After `BOARD` comes the board, one line per row: `#` is filled, `.` is the gap. After each `PIECE <name>` comes that piece, one line per row: `#` is part of the piece, `.` is blank, so a piece may be drawn inside a larger blank box. Rows run top to bottom, columns left to right.

## When a piece fills the gap

In the game a piece goes in **exactly as drawn**: it can be slid to any position, but never rotated and never mirrored. So a piece fills the gap when its `#` cells, slid as one rigid shape, land on all of the gap's cells and nothing else.

To compare, take the piece's `#` cells and the gap's `.` cells as (row, column) sets, shift each so its smallest row and smallest column are 0, and compare the sets. The blank `.` around a piece's cells does not count, so the box a piece is drawn in does not matter. A piece that would only fit turned or mirrored does not fit, and neither does a different shape with the same number of cells. Several pieces may fit, or none.

## Output format

Explain briefly, then end the reply with `<answer>`, the name of each piece that fills the gap, one per line in any order, and `</answer>`, each on a line of its own. If no piece fills it, the only line is `none`. For example:

```
<answer>
B
</answer>
```
