---
name: best-drop
description: Find the best drop for the current piece in a falling-block puzzle from a screenshot of the board, the piece in hand and the pieces still to come.
---

# Best drop in a block puzzle

## The board and pieces

The board is 10 columns wide and 8 rows tall. Read each cell from the screenshot as filled (any colour) or empty. The seven pieces, as they first appear (rotation 0):

```
I  ####     J  #..     L  ..#     O  ##
            ###        ###           ##

S  .##      T  .#.     Z  ##.
   ##.         ###        .##
```

## How a drop works

- Choose a rotation (0 to 3 quarter turns **clockwise** from the shape above) and a column, then the piece falls straight down from above the board until it rests on a filled cell or the floor. It never slides sideways under an overhang.
- Every row that becomes full is removed and the rows above it move down.
- If the piece cannot fit on the board (it would rest partly above the top row), the game is lost: worse than any other result.

## Choosing the drop

The puzzle is scored by how many filled cells remain once the last piece has landed: fewer is better. The person names the pieces still to come, but not their order. Assume they come in the order that is worst for you; you see each piece only when it arrives and then place it as well as you can. Choose the drop for the current piece that leaves the fewest cells in that worst case. Look ahead through all the coming pieces: the drop that looks best right now, or clears the most rows right now, is not always best.

## Output format

End your reply with an `<answer>` block of two lines: the rotation (clockwise quarter turns, 0 to 3) and the column of the piece's leftmost cell, counted from 1 at the left edge. If several drops are equally good, give any one of them. For example:

```
<answer>
Rotation: 1
Column: 4
</answer>
```
