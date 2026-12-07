---
name: match-the-target
description: Work out the sprite operations (quarter turns, mirroring, palette swaps) that turn one pixel-art sprite into another, so the variant can be made at runtime instead of shipped as its own file.
---

# Find the edits that make a sprite variant

Someone gives you a pixel-art sprite and a variant of it, both small PNG files in the studio's palette, and wants the engine operations that turn the sprite into the variant exactly, pixel for pixel.

## The palette

Every pixel is one of eight colors:

| Name | Hex |
|---|---|
| black | `#1A1C2C` |
| white | `#F4F4F4` |
| red | `#B13E53` |
| green | `#38B764` |
| blue | `#3B5DC9` |
| yellow | `#FFCD75` |
| orange | `#EF7D57` |
| purple | `#5D275D` |

## The operations

The engine applies a list of operations in order, the first one first:

- `rotate 90`, `rotate 180`, `rotate 270`: turn the whole sprite **clockwise** by that many degrees.
- `flip horizontal` mirrors left and right (the left column becomes the right one); `flip vertical` mirrors top and bottom.
- `recolor` with color changes, such as `recolor red>blue green>white`: every red pixel becomes blue and every green pixel white, **all at once**, so `recolor red>blue blue>red` swaps red and blue. Each color is changed at most once in a recolor; colors not named stay as they are.

At most four operations. Check your list by applying it to the sprite and comparing every pixel with the variant: a turn or flip that only looks right is not enough.

## Output format

Explain briefly, then end your reply with `<answer>` on a line of its own, then one operation per line in the order the engine applies them, exactly as written above (for example `flip horizontal`, then `recolor red>purple`), then `</answer>` on a line of its own.
