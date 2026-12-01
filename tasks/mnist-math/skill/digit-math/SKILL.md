---
name: digit-math
description: Recognizes digits from 28x28 pixel grids and applies a given arithmetic operator (add, subtract, multiply) to them. Use when asked to read two handwritten digit images and compute the result.
---

# Digit math

## Read the Input

- You are given two images of handwritten digits (0–9) and an operator: `add`, `subtract`, or `multiply`.
- Each image is presented as 28 rows of 28 characters, top to bottom. Each row is exactly 28 characters long, with no spaces.
- A `.` (period) represents blank paper; the characters `: - = + * # % @` represent ink from faintest to darkest. Use them only as visual cues.

## Identify the Digits

- Look at the overall shape of the ink to decide which digit each image shows. Consider loops, strokes, openings, curves, and the position of stroke ends.
- Digits are handwritten, so they may be slanted, thick, thin, or have broken strokes. Base your decision on the most plausible digit that matches the general pattern.

## Apply the Operator

- The two images are in a specific order: the first image given is the "first" digit, the second is the "second" digit.
- Use the operator on the two digits you read:
  - `add`: first_digit + second_digit
  - `subtract`: first_digit - second_digit (may be negative)
  - `multiply`: first_digit * second_digit

## Report the Answer

- Your answer must include, in the order they will be listed: the original first image number (as it was given), the original second image number, the operator (exactly as given), the digit you read from the first image, the digit you read from the second image, and the computed result.
- Echo the image numbers and the operator exactly as they appeared in the input—do not rename or reformat them.
- The result must be an integer; it may be negative.

## General Rules

- Use any tools you have (Python, shell) to parse, manipulate, or visualize the grids. You are free to write scripts that help you decide the digits.
- There is always a correct answer for every case; do not decline or say you cannot solve it.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value.

```json
{
  "first": "<a whole number, not text: the first image's number, as given>",
  "second": "<a whole number, not text: the second image's number, as given>",
  "operator": "<one of add, subtract, multiply>",
  "first_digit": "<a whole number, not text: the digit, 0 to 9, that the first image shows, as read from its rows>",
  "second_digit": "<a whole number, not text: the digit, 0 to 9, that the second image shows, as read from its rows>",
  "result": "<a whole number, not text: the operator applied to first_digit and second_digit, e.g. 7 * 3 = 21; may be negative>"
}
```

Its fields:

- `first` (whole number): The first image's number, as given
- `second` (whole number): The second image's number, as given
- `operator` (one of `add`, `subtract`, `multiply`): The operator, as given
- `first_digit` (whole number): The digit, 0 to 9, that the first image shows, as read from its rows
- `second_digit` (whole number): The digit, 0 to 9, that the second image shows, as read from its rows
- `result` (whole number): The operator applied to first_digit and second_digit, e.g. 7 * 3 = 21; may be negative
