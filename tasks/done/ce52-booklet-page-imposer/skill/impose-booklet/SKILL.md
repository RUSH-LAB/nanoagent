---
name: impose-booklet
description: Lay out a document's pages on folded sheets for printing as a saddle-stitched booklet, saying which page goes where on each side of each sheet.
---

# Lay out a booklet for printing

A booklet is printed on sheets that are printed on both sides, stacked, folded in half and stapled at the fold.
Each side of a sheet holds two pages, one left of the fold and one right of it. This skill says which page goes on
which half of which side, so the person can print it and get the pages in reading order.

## The steps

1. List the booklet's pages in reading order. They are the document's pages, numbered as the document numbers
   them (page 1 is the document's first page), unless the person says otherwise:
   - If they want only some pages, the list is just those pages, still under their numbers in the document (a
     booklet of pages 5 to 8 is 5, 6, 7, 8, not 1, 2, 3, 4).
   - If they want a blank page somewhere (say, inside the front cover), put a blank into the list at that spot.
   If the document is a PDF, count its pages from the file (the environment has `pypdf`).
2. If the number of pages in the list is not a multiple of four, add blank pages **at the end of the list** until it
   is. Every sheet holds four pages. The blanks always go at the end, after the last page, even if that page looks
   like a back cover.
3. Build the sheets from a working copy of the list, outside sheet first. For sheet 1, then sheet 2, and so on until
   the list is empty, take four pages in exactly this order and remove each from the list as it is taken:
   - front left: the **last** page left in the list;
   - front right: the **first** page left;
   - back left: the next **first** page left;
   - back right: the next **last** page left.

   With pages 1 to 8: sheet 1 is front 8 and 1, back 2 and 7; sheet 2 is front 6 and 3, back 4 and 5.

## Output format

End your reply with `<answer>` on a line of its own, then two lines per sheet, sheet 1 first, then `</answer>` on a
line of its own:

- `Sheet N front: L R`
- `Sheet N back: L R`

where `L` and `R` are the pages on the left and right of the fold, each written as its page number in the document
or as `blank`. With pages 1 to 6, that is:

```
<answer>
Sheet 1 front: blank 1
Sheet 1 back: 2 blank
Sheet 2 front: 6 3
Sheet 2 back: 4 5
</answer>
```
