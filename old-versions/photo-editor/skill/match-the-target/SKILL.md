---
name: match-the-target
description: Reconstructs the shortest sequence of rotations, flips, and a recolor edit that transforms a 6x6 picture into its target. Use it when given before/after pixel grids.
---

# Match the target

## Task

Given a starting 6x6 grid of color letters and a target 6x6 grid, determine the shortest list of edits that, applied in order, transforms the starting grid into the target.

## Grid and colors

Each grid has 6 rows and 6 columns. Row 1 is the top row. Pixels are represented by a single letter: K black, W white, R red, G green, B blue, Y yellow, O orange, P purple.

## Edit types

Write each edit exactly as shown, in lower case apart from the color letters:

- A rotation is the word `rotate`, a space, and the degrees (90, 180 or 270): turn the whole grid clockwise by that much.
- A flip is the word `flip`, a space, and then `horizontal` to mirror the grid left-right (swap columns) or `vertical` to mirror it top-bottom (swap rows).
- `recolor` followed by one or more `old>new` pairs separated by single spaces, such as `recolor K>B G>O`: replace every pixel of each old color with its new color, all at once. Include only colors that actually change, sorted alphabetically by the old color.

## Finding the answer

For any reachable target, the geometry (rotations/flips) is exactly one of eight possible compositions: no geometry, a single rotation, a single flip, or a rotation followed by a flip. After that, at most one recolor is needed.

Try the eight geometric arrangements in this fixed order:

1. no geometry
2. rotate by 90 degrees
3. rotate by 180 degrees
4. rotate by 270 degrees
5. horizontal flip
6. vertical flip
7. rotate by 90 degrees, then horizontal flip
8. rotate by 90 degrees, then vertical flip

For each arrangement, apply it to the starting grid and compare the result pixel by pixel with the target. Check whether every distinct color in the result maps to exactly one color in the target; if two pixels of the same result color have different target colors, that arrangement cannot work. If it works, the candidate answer is that arrangement plus a recolor edit mapping each changed color (or none if colors already match). The recolor edit lists only the old colors that need changing, sorted alphabetically by the old color.

Select the candidate with the fewest total edits. If two candidates have the same number of edits, choose the one whose geometric arrangement appears earlier in the order above.

## Output

Your answer is the list of edits, in order, that should be applied. The list may be empty if no edits are needed, but otherwise it holds at most two geometry edits followed by at most one recolor edit.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "edits": [
    "<one edit, written as above>"
  ]
}
```

Its fields:

- `edits` (list): The edits that turn the picture into the target, in order, at most 4

If the task cannot be done for the case you are given (for example, the target cannot be reached with these edits), write `{"refused": "<why>"}` to `answer.json` instead.
