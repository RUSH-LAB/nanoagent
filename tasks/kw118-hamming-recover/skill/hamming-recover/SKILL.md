---
name: hamming-recover
description: Recovers Hamming(7,4) data by computing parity syndromes, then saves corrected words, payloads, and error positions as JSON. Use when asked to repair damaged binary strings.
---

# Hamming recover

## Task

For each input codeword, compute the Hamming(7,4) recovery and write the result to `result.json` in your working directory directory. Use exactly that path and create no other file besides `answer.json`.

## Input codewords

Each codeword is a string of exactly 7 binary characters. Number its positions 1 through 7 from left to right. Positions 1, 2, and 4 are even-parity bits. Positions 3, 5, 6, and 7 are the payload bits, in that order.

## How to recover each codeword

Compute the syndrome as the XOR of the 1-indexed positions that contain a `1`. Then:

- If the syndrome is 0: there is no error. The corrected position is 0, the corrected word is the original codeword, and the payload is the bits at positions 3, 5, 6, and 7 of that original word.
- If the syndrome is 1 through 7: flip the bit at that position (change 0 to 1 or 1 to 0) to form the corrected word. The corrected position is that syndrome value. The payload is the bits at positions 3, 5, 6, and 7 of the corrected word.

There is at most one flipped bit per codeword, so the syndrome directly identifies the error position. Process the codewords in the order they are given. After correction, the corrected word’s syndrome should be 0.

## Write `result.json`

Create one JSON file named `result.json` in your working directory directory. It must contain one JSON object with exactly these keys, sorted alphabetically:

- `corrected`: array of strings; the corrected 7-character binary words, in the same order as the input codewords.
- `corrected_positions`: array of integers; the corrected position for each codeword, with 0 meaning no error.
- `payloads`: array of strings; the 4-character payload from each corrected word, in the same order.
- `syndromes`: array of integers; the computed syndrome for each codeword, in the same order.

The file must be exactly what `json.dumps(result, sort_keys=True)` produces with default separators.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "path": "<the path of the file you wrote besides answer.json, relative to your working directory, such as reports/x.json (never absolute)>",
  "result": {
    "syndromes": [
      <a whole number: integer>
    ],
    "corrected_positions": [
      <a whole number: integer>
    ],
    "corrected": [
      "<string>"
    ],
    "payloads": [
      "<string>"
    ]
  }
}
```

Its fields:

- `path` (text): the path of the result file you wrote, exactly `result.json`
- `result` (object): the same object you wrote to `result.json`
  - `syndromes` (list): the syndrome of each codeword, in input order
  - `corrected_positions` (list): the flipped position of each codeword, 0 when none
  - `corrected` (list): the corrected seven-bit words
  - `payloads` (list): the four-bit payloads
