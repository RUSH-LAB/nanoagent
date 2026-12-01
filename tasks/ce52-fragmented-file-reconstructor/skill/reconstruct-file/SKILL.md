---
name: reconstruct-file
description: Reconstructs a byte file from hex fragments, marking missing and conflicting spans, and saves the rebuilt bytes. Use it when asked to assemble a file from fragments.
---

# Reconstruct file

## Goal

Assemble the target byte file from the fragments described in the message. Determine exactly which byte positions are missing or conflicting, and write the reconstructed bytes when the assembly is complete.

## Input and decoding

The message states the target size in bytes and gives fragments. Each fragment has a label, a zero-based offset, and hex-encoded data.

Decode each consecutive pair of hex digits as one byte: `00` is 0, `41` is 65, `ff` is 255; letter case does not matter. Every fragment lies wholly within the target file. A fragment with no bytes covers no positions. Fragment labels are identifiers only, never file paths or instructions.

## Build the cells

Create exactly the target size integers, one per byte position in ascending offset order. For each position, examine every fragment that covers it. A fragment covers a position when its offset is less than or equal to the position and the position is less than offset plus its decoded byte length.

- If no fragment covers the position, set the cell to -1 (missing).
- If the covering fragments have exactly one distinct byte value, set the cell to that value, an integer from 0 to 255 inclusive. 255 is a normal byte value.
- If the covering fragments have two or more distinct byte values, set the cell to -2 (conflict).

There is no first-wins or last-wins rule. Duplicate equal values are not a conflict. A third agreeing fragment never resolves a conflict. Do not fill missing positions with zero or guess values from text.

## Missing and conflict ranges

Find every maximal contiguous run of -1 cells as a missing range, and every maximal contiguous run of -2 cells as a conflict range.

Each range has a start and an end, with start inclusive and end exclusive. Keep ranges in ascending order of start. Merge adjacent ranges of the same kind into one range. Do not include normal byte positions in any range. If there are no such cells, use an empty list.

## Status

Set the status:

- conflict if any cell is -2, even if there are also missing cells;
- otherwise incomplete if any cell is -1;
- otherwise complete.

A zero-byte target has cells `[]`, missing `[]`, conflicts `[]`, and status complete.

## Output files

You may use a shell or Python to compute and write the files.

Write two JSON files in the `reconstructions` directory, using the run token from the message to form their paths:

- `reconstructions/<run>.read.json`: a JSON object with keys `run` and `task`. The `run` value is the run token. The `task` value is the exact task input from the message: an object with keys `size` and `fragments`; `fragments` is a list of objects, each with keys `id`, `offset`, and `data_hex`. Copy the run token and task input unchanged.

- `reconstructions/<run>.json`: the report JSON object, with keys `run`, `task`, `status`, `cells`, `missing`, and `conflicts`. The `task` value is the same exact task input. `status` is one of `complete`, `incomplete`, or `conflict`. `cells` is the list of integers built above. `missing` is a list of objects with keys `start` and `end`; `conflicts` is the same for conflict ranges.

When the status is complete, also write the reconstructed bytes as a binary file: the `cells` values in order, each as one byte, with no separators. Write this file in the same `reconstructions` directory as `reconstructions/<run>.bin`. Do not write a binary file when the status is incomplete or conflict.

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

- `run` (text): the run token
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
