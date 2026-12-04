---
name: digit-math
description: Read two handwritten digits from images and add, subtract or multiply them, giving each digit and the result.
---

# Digit math

## The images

Each image is one handwritten digit, 0 to 9, from the MNIST dataset: a 28x28 grayscale PNG, the stroke light on a black background. A pixel's value runs from 0, no ink, to 255, the brightest ink.

## Reading a digit

Look at each image and decide from the overall shape of the ink: its loops, strokes and openings, and where the strokes start and end. Handwriting can be slanted, thick, thin or broken; pick the most plausible digit. Python with Pillow is available if you need an image's pixels, for example to enlarge it, crop it to the inked area or count its loops, but the decision is yours. Do not describe the pixels row by row in your reply.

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
