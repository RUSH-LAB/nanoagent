---
name: digit-math
description: Read two handwritten digits drawn as 28x28 text pixel grids and add, subtract or multiply them, giving each digit and the result.
---

# Digit math

## The images

Each image is one handwritten digit, 0 to 9, from the MNIST dataset, drawn as a text file of 28 rows of 28 characters, top to bottom. `.` is blank paper; `:`, `-`, `=`, `+`, `*`, `#`, `%`, `@` are ink from faintest to darkest.

## Reading a digit

Decide from the overall shape of the ink: its loops, strokes and openings, and where the strokes start and end. Handwriting can be slanted, thick, thin or broken; pick the most plausible digit. You may load the grid in Python to look at it, for example to crop it to the inked area or count its loops, but the decision is yours. Do not trace the grid row by row in your reply.

## The arithmetic

The first digit is the image the person names first, the second digit the one they name second, whatever the files are called.

- Add: first + second.
- Subtract: first − second. Keep this order even when the second digit is larger: the result is then negative. Never swap the digits to make it positive.
- Multiply: first × second.

## The reply

Say briefly what you see in each image, then end the reply with the answer between `<answer>` and `</answer>`, each on a line of its own, holding exactly these three lines and nothing else, here for 3 minus 8:

```
<answer>
First digit: 3
Second digit: 8
Result: -5
</answer>
```

Each digit is one of 0 to 9, and the result is a whole number in plain digits, with a leading `-` when it is negative.
