---
name: compose-canvas
description: Work out the colour of every LED of a small RGB LED matrix from a design drawn as rectangles in an Inkscape SVG.
---

# Colours of an LED matrix from an SVG design

People draw icons for small RGB LED matrices (8x8 and the like) in Inkscape, as filled rectangles on a grid where one SVG unit is one LED, and need each LED's colour to put in their code.

## Reading the SVG

- The `viewBox` gives the matrix: `0 0 <width> <height>`, one unit per LED. LED (column x, row y) is the square from x to x+1 and y to y+1; columns count from 0 at the left, rows from 0 at the top.
- Every shape is a `<rect>` with whole-number `x`, `y`, `width` and `height`. It covers the LEDs with x ≤ column < x + width and y ≤ row < y + height. A part of a rectangle outside the page lights nothing; a rectangle wholly outside it lights nothing at all.
- A rectangle's colour is the `fill` in its `style`: `#ff0000` red, `#00ff00` green, `#0000ff` blue, `#ffff00` yellow, and `#000000` black, which is an LED that is off. Black is a colour like the others: a black rectangle turns off the LEDs under it.
- Rectangles sit in Inkscape layers (`<g inkscape:groupmode="layer">`). A layer whose `style` holds `display:none` is hidden: its rectangles are not part of the design. A layer with `transform="translate(dx,dy)"` moves every rectangle in it by dx columns and dy rows.
- What is later in the file is drawn on top: the layers stack bottom to top in file order, and within a layer each rectangle covers those before it. Each LED takes the colour of the topmost visible rectangle covering it, and is off if none does.

## Output format

End your reply with `<answer>` on a line of its own, then one line per row of LEDs, the top row first, each holding one letter per LED from left to right with no spaces: `R` red, `G` green, `B` blue, `Y` yellow and `.` off (for example `.RR..RR.`), then `</answer>` on a line of its own.
