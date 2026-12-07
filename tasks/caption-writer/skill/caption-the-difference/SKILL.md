---
name: caption-the-difference
description: Write a clue in the pixel puzzle game's clue language that is true of one 6 by 6 sprite and false of the other.
---

# Writing a level's clue

In the pixel puzzle game, each level shows two sprites side by side and one clue; the player taps the sprite the clue describes. Your job is to write the clue for a level: it must be true of the sprite it points to (the answer) and false of the other one (the decoy). The game's parser only accepts the clue language below.

## Reading a sprite

Each sprite is a PNG file of 6 rows by 6 columns of pixels, exported scaled up: every pixel is a square block of one color, and the image is 6 blocks wide and 6 blocks high. Read one color per block. Rows are numbered 1 (top) to 6 (bottom), columns 1 (left) to 6 (right). Every block is one of the game's eight palette colors, exactly (RGB):

- black (0, 0, 0)
- white (255, 255, 255)
- red (220, 40, 40)
- green (40, 160, 60)
- blue (40, 90, 220)
- yellow (250, 210, 40)
- orange (245, 140, 30)
- purple (140, 60, 180)

Pillow is installed, so `from PIL import Image` can read the files.

## The clue language

A clue is 1 to 3 facts joined by `and` or commas. Each fact is one of:

- `<color> in <region>`: true when at least one block of that color is in the region;
- `no <color> in <region>`: true when no block of that color is in the region;
- `<color> anywhere` and `no <color> anywhere`: the same for the whole sprite.

Colors are the eight words above. Regions:

- `top-left`, `top-right`, `bottom-left`, `bottom-right`: the four 3 by 3 quarters;
- `top half` (rows 1 to 3), `bottom half` (rows 4 to 6), `left half` (columns 1 to 3), `right half` (columns 4 to 6);
- `row 1` to `row 6` and `column 1` to `column 6`;
- `middle`: the center 2 by 2, rows 3 and 4, columns 3 and 4.

A clue is right when **every** fact is true of the answer sprite and **at least one** fact is false of the decoy. One fact is usually enough. Mind which sprite is which: a clue that fits the decoy and not the answer sends players the wrong way.

## Method

Read both sprites into grids and find the blocks where they differ. For a color in the answer but not in the decoy at some block, look for a region around it that holds that color in the answer and not in the decoy, and write `<color> in <region>`. For a color in the decoy but not in the answer, find a region that holds it in the decoy and not in the answer, and write `no <color> in <region>`. Check the clue against both grids before giving it.

## Output format

Say briefly how the clue tells the sprites apart, then end the reply with the clue alone between `<answer>` and `</answer>`, each on a line of its own:

```
<answer>
red in top-left
</answer>
```
