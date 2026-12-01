---
name: find-top-item
description: Finds which item on an OCR receipt has the highest printed line total. Use it when asked to identify the costliest line item.
---

# Find top item

## Goal
Find the item line whose printed line total is the largest, and return that item's full name exactly as printed on the receipt.

## Reading the receipt
- The receipt is an OCR file in your working directory, named in the message. It holds each OCR word with its position as a rectangle (left, top, right, bottom). The words are not necessarily listed in reading order.
- Positions are in pixels. The y coordinate grows downward. Words on the same printed line have nearly the same y, within a pixel or two.
- Reconstruct the printed lines by grouping words with nearly equal y values, then sorting each group's words by x from left to right.
- Each item line contains, left to right: the item's name (one to three words), a quantity, the letter "x", a unit price, and the line total at the far right.
- There are also summary lines after the item lines; ignore them when looking for the highest item line total.

## Choosing the highest line total
- Compare only the printed line totals. Do not compute the total from the quantity and unit price.
- Treat line totals as plain numbers. Ignore currency symbols or formatting. Do not round, estimate, or adjust any total.

## Tie-breaking
- If two or more item lines have the same highest line total, choose the item whose line is highest on the receipt by y position.
- If tied lines are on the same printed line, choose the one that appears leftmost.

## What to return
- Return the complete item name exactly as printed (same capitalization, single spaces between words), including all words of the name, but excluding the quantity, the "x", the unit price, and the line total.
- You may use a shell, Python, or any other available tool to parse and compare the OCR data.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "item": "<the full name of the item with the highest line total, as printed on the receipt>"
}
```

Its fields:

- `item` (text): The full name of the item with the highest line total, as printed on the receipt
