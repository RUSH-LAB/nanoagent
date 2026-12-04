---
name: compose-canvas
description: Computes final pixel colors after painting clipped rectangle layers in order. Use it when asked to build a canvas from ordered rectangles.
---

# Compose canvas

## Task

You are given the canvas width and height, the background color, and a list of rectangle layers already in paint order. Compute the final color of every pixel.

## Coverage

- A layer has an `id`, a `color`, horizontal boundaries `x0` and `x1`, and vertical boundaries `y0` and `y1`.
- A layer covers the pixel at column `x`, row `y` when `x0 <= x < x1` and `y0 <= y < y1`.
- If `x0` equals `x1` or `y0` equals `y1`, the layer covers nothing.

## Painting

- Begin with all pixels set to the background color.
- Process the layers in the exact order given. Do not reverse them.
- For each non-empty rectangle, assign its color to every pixel it covers.
- Later layers overwrite earlier layers.
- The final color of a pixel is the color of the last layer that covered it.
- Colors are opaque; the blank color behaves exactly like any other color. There is no transparency or blending.

## Coordinate system

- The canvas is `height` rows tall and `width` columns wide.
- The origin `(0,0)` is the first row, first column.
- The horizontal coordinate increases from the first column toward the last column.
- The vertical coordinate increases from the first row toward the last row.
- The first row of the output grid corresponds to vertical coordinate 0.
- Produce exactly `height` rows, each with exactly `width` entries. Every entry must be one of `.`, `R`, `G`, `B`, `Y`.

## Workspace files

`<run>` is the run token given in the message. Create the `canvases` directory if needed and write these two files.

### `canvases/<run>.read.json`

The read receipt, with exactly these keys:

- `run`: the run token
- `task`: the task input, an object with exactly the keys `case_id`, `order` (the requested paint order) and `background` (the background color), as given in the message
- `width`: the canvas width, a whole number
- `height`: the canvas height, a whole number
- `layers`: the clipped layers, unchanged and in the order given, each an object with exactly the keys `id`, `color`, `x0`, `x1`, `y0`, `y1` (the boundaries as whole numbers)

### `canvases/<run>.json`

The canvas report, with exactly these keys:

- `run`: the same run token
- `task`: the same task object
- `grid`: the computed final colors, a list of rows from the first row down, each a list of color strings from the first column across

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: the same object as the canvas report, of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "run": "<the run token>",
  "task": {
    "case_id": "<the case name>",
    "order": "<forward or reverse>",
    "background": "<one of ., R, G, B, Y>"
  },
  "grid": [
    [
      "<one of ., R, G, B, Y>"
    ]
  ]
}
```
