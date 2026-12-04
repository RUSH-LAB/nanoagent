---
name: digit-math
description: Read two handwritten digits drawn as 28x28 text pixel grids and add, subtract or multiply them, reporting each digit read and the result.
---

# Digit math

## The images

Each image is one handwritten digit, 0 to 9 (MNIST style), drawn as 28 rows of 28 characters, top to bottom. `.` is blank paper; `:`, `-`, `=`, `+`, `*`, `#`, `%`, `@` are ink from faintest to darkest. An image may come pasted in the message or as a text file.

## Reading a digit

Decide from the overall shape of the ink: loops, strokes, openings, where strokes start and end. Handwriting can be slanted, thick, thin or broken; pick the most plausible digit. Do not trace the grid row by row in your reply. You may load the grid in Python to look at it (for example, crop to the inked area or count loops), but the decision is yours.

## The arithmetic

The first image is the first digit, the second image the second digit, in the order the person gives them.

- add: first + second
- subtract: first − second (it can be negative)
- multiply: first × second

## The reply

Say briefly what you see in each image, then end with exactly these lines:

```
First digit: <digit>
Second digit: <digit>
Result: <whole number, with a minus sign if negative>
```
