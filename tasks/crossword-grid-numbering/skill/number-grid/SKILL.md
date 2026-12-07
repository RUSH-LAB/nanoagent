---
name: number-grid
description: Number a crossword grid's across and down entries by the standard convention and list each clue number with its entry's length.
---

# Numbering a crossword grid

A grid comes as rows of squares, top to bottom, usually a text file with one line per row where `#` is a black square and `.` a white one, or described in words. Number it the way published crosswords are numbered:

- An **entry** is a run of two or more white squares in a row (across, left to right) or in a column (down, top to bottom), bounded by black squares or the grid's edge. A white square on its own in a row or a column is no entry in that direction.
- Read the squares row by row from the top, left to right in each row. Each white square that starts at least one entry (an across entry, a down entry, or both) gets the next number, starting from 1. A square that starts both an across and a down entry has one number for both.
- A square that starts no entry gets no number, even when it is white.

The length of an entry is the number of white squares it spans. Count carefully on large grids; a short script reading the grid file is the safest way.

## Output format

End your reply with `<answer>`, then two lines, then `</answer>`, each on a line of its own:

- `Across: ` followed by every across entry as its number and its length in parentheses, in number order, separated by `, `;
- `Down: ` followed by every down entry the same way.

For example:

```
<answer>
Across: 1 (3), 4 (4), 6 (3)
Down: 1 (2), 2 (5), 3 (3), 5 (2)
</answer>
```
