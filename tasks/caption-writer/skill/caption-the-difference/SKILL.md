---
name: caption-the-difference
description: Finds a true statement about one 6x6 picture that is false of the other. Use when asked to compare two colored grids and write a caption.
---

# Caption the difference

## Goal
Write a caption that is true of the first picture and false of the second picture.

## Input
The message contains two 6x6 pictures. Each picture is a grid of colored pixels. Rows are numbered 1 (top) to 6 (bottom); columns are numbered 1 (left) to 6 (right). If a picture is given as strings, the first string is row 1 and the first character of each string is column 1.

Pixels may be shown as single letters: K black, W white, R red, G green, B blue, Y yellow, O orange, P purple. Use full color words in the caption.

## Caption rules
A caption is 1 to 3 facts joined by "and" or commas. Each fact is one of:
- `<color> in <region>`: true if at least one pixel of that color is in that region.
- `no <color> in <region>`: true if no pixel of that color is in that region.
- `<color> anywhere` or `no <color> anywhere`: same for the whole picture.

Colors: black, white, red, green, blue, yellow, orange, purple.

Regions:
- top-left, top-right, bottom-left, bottom-right (the four 3x3 quarters)
- top half, bottom half (rows 1-3, rows 4-6)
- left half, right half (columns 1-3, columns 4-6)
- row 1 through row 6
- column 1 through column 6
- middle (the center 2x2, rows 3-4 and columns 3-4)
- anywhere (the whole picture)

Ignore case, extra spaces, and an optional "the".

## Correctness
Every fact in the caption must be true of the first picture, and at least one fact must be false of the second picture. For a one-fact caption, that one fact is true in the first picture and false in the second.

## Method
Compare the two grids cell by cell. Find a position where the pictures differ and a color that appears in one picture but not the other at that position. Then choose a region containing that position that has no pixel of that color in the other picture.

- If the first picture has that color in the region and the second does not, use `<color> in <region>`.
- If the second picture has that color in the region and the first does not, use `no <color> in <region>`.

One fact is usually enough. If needed, combine up to three facts with "and", making sure all facts are true of the first picture and at least one is false of the second.

## Additional rules
- All needed information is in the two pictures; do not use external data.
- You may use a shell, Python, or any of your own tools to inspect or compare the grids.
- If more than one caption is valid, any valid caption is acceptable.
- Every valid input has at least one valid one-fact caption; do not refuse the task.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "caption": "<a caption true of the first picture and false of the second>"
}
```

Its fields:

- `caption` (text): A caption true of the first picture and false of the second
