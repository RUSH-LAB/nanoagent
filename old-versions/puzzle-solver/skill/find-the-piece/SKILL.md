---
name: find-the-piece
description: Finds which piece exactly fills a hole in a picture by sliding only, without rotating or flipping. Use it when asked to match a shape to a hole.
---

# Find the piece

## Goal
Given a picture with a hole and several pieces, identify the piece that can be translated so its filled cells exactly cover the hole's cells.

## What the input uses
- In the picture, `#` is a filled cell and `.` is a hole cell.
- In a piece, `#` is part of the piece and `.` is empty padding.
- Rows grow downward; columns grow to the right.

## Matching rules
- A piece may be moved, but never turned, rotated, or flipped.
- Ignore the `.` padding around a piece; only its `#` cells define its shape.
- Normalize the hole: take the hole's `.` cells and subtract the smallest row and smallest column among them.
- Normalize each piece: take the piece's `#` cells and subtract the smallest row and smallest column among them.
- A piece fills the hole exactly if its normalized set of cells is identical to the hole's normalized set. Every hole cell must be covered, and every piece cell must be inside the hole; no extra cells are allowed.
- Compare normalized sets of coordinate positions, not bounding rectangles. Several pieces may be the same shape in different orientations; their drawn rectangles can look different while their normalized sets do not match.

## Working it out
1. Extract all hole positions from the picture.
2. For each piece, extract its filled positions.
3. Subtract the minimum row and minimum column from each set.
4. Compare the normalized sets.
5. Give the label of the piece whose set matches.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "piece": "<the label of a piece that fills the hole exactly as drawn, without turning or flipping it>"
}
```

Its fields:

- `piece` (text): The label of a piece that fills the hole exactly as drawn, without turning or flipping it
