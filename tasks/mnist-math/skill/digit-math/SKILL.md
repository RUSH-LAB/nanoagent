---
name: digit-math
description: Read handwritten numbers from scanned sheets of MNIST digits and add, subtract, multiply, divide or average them, giving each number and the result.
---

# Digit math

People send scans of numbers written by hand on squared paper and want them added up, subtracted, multiplied, divided or averaged. Read every number carefully, box by box, before doing any arithmetic.

## The sheets

Each image is a scanned sheet of squared paper with handwritten numbers on it, digits from the MNIST dataset. The boxes are 28 pixels square and line up with the image's edges: the box in row r and column c (both counted from 0, top left) covers pixel rows 28r to 28r+27 and pixel columns 28c to 28c+27. The paper is white and the ink dark (pixel 255 is blank paper, 0 the darkest ink).

Every number sits on a row of boxes of its own: its first digit is in the leftmost box (column 0), and it has one digit, 0 to 9, in each box up to its last digit, with no blank box inside it. The boxes after its last digit are blank. A row with no ink at all is a blank line and holds no number; there can be blank lines anywhere on the sheet.

## Reading a number

1. Find the rows of boxes that hold ink, and on each one how many boxes, from column 0, hold a digit.
2. Read each box on its own: crop it and enlarge it (Python with Pillow is available, e.g. crop the box and resize it 10 times with nearest-neighbour), then decide the digit from the overall shape of the ink: its loops, strokes and openings, and where the strokes start and end. Do not describe the pixels row by row in your reply.
3. The number is its digits read left to right. A number may start with one or more 0 boxes (forms with a fixed number of boxes are filled that way): those zeros do not change its value, so the boxes 0 0 4 7 are the number 47.

Check that you have read exactly one digit for every box that holds ink, and found every row with ink, before doing any arithmetic. In your reply, say briefly what you read on each sheet.

## The arithmetic

The numbers are taken sheet by sheet, in the order the person names the sheets, whatever the files are called, and on each sheet from the top row down: number 1 is the top number of the sheet named first.

- **Add** (a total or sum): number 1 + number 2 + … + the last.
- **Subtract**: number 1 minus every later number, in order (number 1 − number 2 − number 3 …). Never reorder them to keep the result positive: it may be negative.
- **Multiply** (a product): number 1 × number 2 × … × the last.
- **Divide**: number 1 ÷ number 2 as a whole-number quotient and a remainder: the quotient is rounded down, and the remainder is number 1 − quotient × number 2, so it is at least 0 and less than number 2. If number 2 is 0, there is no result.
- **Average** (a mean): the sum of all the numbers divided by how many there are, rounded to 2 decimal places; a value exactly halfway is rounded up (2.125 becomes 2.13, 2.375 becomes 2.38, 2.5 stays 2.50).

## Output format

Your reply may say anything first, and ends with the answer between `<answer>` and `</answer>`, each on a line of its own, holding exactly one line `Number K: N` per number, numbered from 1 in the order above, and then the result line, and nothing else. Each number N is written as its value in plain digits, without leading zeros. Here for 6130 minus 2875:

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
