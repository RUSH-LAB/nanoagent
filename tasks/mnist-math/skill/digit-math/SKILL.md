---
name: digit-math
description: Read handwritten numbers from images of MNIST digits and add, subtract, multiply, divide or average them, giving each number and the result.
---

# Digit math

## The images

Each image is one handwritten number, written as a row of handwritten digits from the MNIST dataset. Every digit fills its own 28x28 cell, and the cells sit side by side with no gap, so the image is 28 pixels tall and 28 pixels wide per digit: a 112-pixel-wide image holds a 4-digit number. Cell 1, the leftmost digit, is columns 0 to 27, cell 2 is columns 28 to 55, and so on. Each cell holds exactly one digit, 0 to 9, light ink on a black background (pixel 0 is no ink, 255 the brightest ink).

## Reading a number

1. Work out how many digits the number has from the image's width (width ÷ 28).
2. Read each cell on its own: crop it and enlarge it (Python with Pillow is available, e.g. crop the cell and resize it 10 times with nearest-neighbour), then decide the digit from the overall shape of the ink: its loops, strokes and openings, and where the strokes start and end. Do not describe the pixels row by row in your reply.
3. The number is its digits read left to right. A number may start with one or more 0 cells (forms with fixed boxes are filled that way): those zeros do not change its value, so the cells 0 0 4 7 are the number 47.

Check that you have read exactly one digit for every cell of every image before doing any arithmetic.

## The arithmetic

The numbers are taken in the order the person names the images, whatever the files are called: number 1 is the image named first.

- **Add** (a total or sum): number 1 + number 2 + … + the last.
- **Subtract**: number 1 minus every later number, in order (number 1 − number 2 − number 3 …). Never reorder them to keep the result positive: it may be negative.
- **Multiply** (a product): number 1 × number 2 × … × the last.
- **Divide**: number 1 ÷ number 2 as a whole-number quotient and a remainder: the quotient is rounded down, and the remainder is number 1 − quotient × number 2, so it is at least 0 and less than number 2. If number 2 is 0, there is no result.
- **Average** (a mean): the sum of all the numbers divided by how many there are, rounded to 2 decimal places; a value exactly halfway is rounded up (2.125 becomes 2.13, 2.375 becomes 2.38, 2.5 stays 2.50).

## The reply

Say briefly what you read in each image, then end the reply with the answer between `<answer>` and `</answer>`, each on a line of its own, holding exactly one line per number, in order, and then the result line, and nothing else. Each number is written as its value in plain digits, without leading zeros. Here for 6130 minus 2875:

```
<answer>
Number 1: 6130
Number 2: 2875
Result: 3255
</answer>
```

The result line is:

- for add, subtract and multiply, a whole number in plain digits, with a leading `-` when it is negative, e.g. `Result: -57`;
- for average, the number with exactly 2 decimal places, e.g. `Result: 61.40`;
- for divide, the quotient, the word `remainder` and the remainder, e.g. `Result: 10 remainder 3`, or `Result: undefined` when number 2 is 0.
