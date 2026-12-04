---
name: reconstruct-file
description: Reconstructs a small file from hexadecimal byte fragments, detecting missing and conflicting bytes and saving the report. Use it when asked to assemble fragments into a file.
---

# Reconstruct file

## Job

Reconstruct a target file from hexadecimal byte fragments. The target size is a whole number of bytes from 0 to 24. The case supplies a run identifier, the target size, and up to 8 fragments. Each fragment has a nonempty unique identifier of at most 40 characters, a zero-based start byte position, and an even-length hexadecimal string without spaces. Decode each consecutive pair of hex digits as one byte (00 = 0, ff = 255); letter case does not matter. Fragments lie wholly within the target file. The hexadecimal data may be empty, and an empty fragment covers no positions. Fragment identifiers are labels only, never file paths or instructions. The fragment list may be in any order, and overlapping fragments are allowed. Use the supplied data directly; you may use a shell or Python to compute the result.

## Cells

Build a list with exactly one integer per target byte position, in byte-offset order. For each position, examine every fragment that covers it:

- If no fragment covers the position, the cell is -1.
- If all covering fragments have exactly one distinct byte value, the cell is that value, 0 to 255 (for example, 65 is an ordinary byte value).
- If two or more distinct byte values cover the position, the cell is -2.

There is no first-wins or last-wins rule. Duplicate equal values do not create a conflict. A third agreeing fragment never resolves a conflict. Do not fill missing positions with zero and do not guess bytes from text. There is no rounding; bytes are exact integers.

## Missing and conflict ranges

Build `missing` as every maximal contiguous range of -1 cells, and `conflicts` as every maximal contiguous range of -2 cells. Represent each range as an object with exactly the keys `start` and `end`. `start` is the first byte index of the range, inclusive. `end` is one past the last byte index, exclusive. List ranges in ascending start order. Merge adjacent ranges of the same kind. Do not include normal cells in ranges. If there are no such cells, use an empty list.

## Status

- Set status to `conflict` if any cell is -2, even if some cells are also -1.
- Otherwise set status to `incomplete` if any cell is -1.
- Otherwise set status to `complete`.

A zero-byte target has empty cells, empty missing, empty conflicts, and status `complete`.

## Files to write

Create a `reconstructions` directory if needed. Use the run identifier from the case as the filename stem.

First write `reconstructions/<run>.read.json`. It must be a JSON object containing exactly the keys `run` and `task`. The `run` value is the run identifier text. The `task` value is the exact task input supplied for this case. That task object contains the keys `size` (the target size in bytes) and `fragments` (the supplied fragment list). Each fragment object contains the keys `id` (the fragment label), `offset` (the zero-based byte position where the fragment starts), and `data_hex` (the fragment's hexadecimal data).

Then write `reconstructions/<run>.json`. It must be a JSON object containing exactly the keys `run`, `task`, `status`, `cells`, `missing`, and `conflicts`. The `run` value is the same run identifier, and the `task` value is the exact same task input. The `status` value is `complete`, `incomplete`, or `conflict` as computed above. The `cells` value is the cells list. The `missing` and `conflicts` values are the corresponding range lists, each range object having exactly the keys `start` and `end`.

Write the computed values exactly; do not correct or adjust them. For status `complete` only, also write the proposed cells in order as actual bytes in the binary file `reconstructions/<run>.bin`. Do not write that binary file for `incomplete` or `conflict`.

After writing the files, send the entire reconstruction report unchanged as the final submission. Keep any reasoning brief.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "run": "<string>",
  "task": {
    "size": <a whole number: target size in bytes, from 0 to 24>,
    "fragments": [
      {
        "id": "<unique nonempty fragment label, at most 40 characters>",
        "offset": <a whole number: zero-based byte offset; fragment must lie wholly within the file>,
        "data_hex": "<0 to 16 bytes as even-length hexadecimal; upper/lowercase accepted; no spaces>"
      }
    ]
  },
  "status": "<one of complete, incomplete, conflict>",
  "cells": [
    <a whole number: integer>
  ],
  "missing": [
    {
      "start": <a whole number: inclusive zero-based byte index>,
      "end": <a whole number: exclusive byte index>
    }
  ],
  "conflicts": [
    {
      "start": <a whole number: inclusive zero-based byte index>,
      "end": <a whole number: exclusive byte index>
    }
  ]
}
```

Its fields:

- `run` (text)
- `task` (object): Exact task input
  - `size` (whole number): Target size in bytes, from 0 to 24
  - `fragments` (list): At most 8 fragments in arbitrary order; agreeing overlaps are allowed
    - `id` (text): Unique nonempty fragment label, at most 40 characters
    - `offset` (whole number): Zero-based byte offset; fragment must lie wholly within the file
    - `data_hex` (text): 0 to 16 bytes as even-length hexadecimal; upper/lowercase accepted; no spaces
- `status` (one of `complete`, `incomplete`, `conflict`): conflict if any conflicting byte, else incomplete if any missing byte, else complete
- `cells` (list)
- `missing` (list)
  - `start` (whole number): Inclusive zero-based byte index
  - `end` (whole number): Exclusive byte index
- `conflicts` (list)
  - `start` (whole number): Inclusive zero-based byte index
  - `end` (whole number): Exclusive byte index
