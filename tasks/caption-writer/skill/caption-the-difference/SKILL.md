---
name: caption-the-difference
description: Writes a caption that is true of the first picture and false of the second. Use it when asked to tell apart two colored pixel grids.
---

# Caption the difference

## Job

You are given two 6-by-6 pictures of colored pixels. Each picture is described by six strings of six letters: the first string is row 1 at the top, the last is row 6 at the bottom, and the first character of each string is column 1 at the left. The letters mean: K black, W white, R red, G green, B blue, Y yellow, O orange, P purple.

Write a caption that is true of the first picture and false of the second. A valid one-fact caption is guaranteed to exist, so you can answer every case.

## Caption facts

A caption is 1 to 3 facts joined by "and" (commas are also accepted). Each fact is one of:

- `"<color> in <region>"` — true if at least one pixel of that color is inside the region.
- `"no <color> in <region>"` — true if no pixel of that color is inside the region.

The region may be `anywhere`: `"<color> anywhere"` means at least one pixel of that color in the whole picture; `"no <color> anywhere"` means none.

Use color words: black, white, red, green, blue, yellow, orange, purple. Single letters K, W, R, G, B, Y, O, P also work. Case, optional "the", and extra spaces are ignored.

## Regions

- top-left, top-right, bottom-left, bottom-right: the four 3-by-3 quarters.
- top half, bottom half: rows 1-3 and rows 4-6.
- left half, right half: columns 1-3 and columns 4-6.
- row 1 through row 6.
- column 1 through column 6.
- middle: the center 2-by-2, rows 3-4 and columns 3-4.

## Truth rule

Every fact in the caption must be true of the first picture. At least one fact must be false of the second picture. Use one fact: one is enough and guaranteed to exist.

## Finding a fact

Find a pixel where the two pictures differ.

- If the first picture has color C there and the second does not, pick a region that contains that pixel and contains no C anywhere in the second picture, then use `"C in <region>"`.
- If the second picture has color C there and the first does not, pick a region that contains that pixel and contains no C anywhere in the first picture, then use `"no C in <region>"`.

Check your fact against both whole pictures before answering. You may use a shell, Python, or any tool you like to compare grids and search for a valid fact. No outside information is needed.

## Your answer

Write `answer.json` in the current directory: one JSON object of this shape, each `<...>` replaced by its value.

```json
{
  "caption": "<a caption true of the first picture and false of the second>"
}
```

Its fields:

- `caption` (text): A caption true of the first picture and false of the second
